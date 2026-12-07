"""Run DemandSense's full forecasting pipeline on every series of the DMart,
Walmart and Avocado datasets — all rows, every store / region / category —
and on three large Kaggle retail datasets (Rossmann, Favorita store sales,
Store Item demand: total, store totals and 200 random series each) —
and score each forecast on held-out data the models never saw.

For each series:
  1. Filter the full file to the series (e.g. Store = 7), then prepare it with
     the app's own preprocess() — exactly what POST /forecast does.
  2. Hold out the last H periods (30 for daily data, 13 for weekly) as a test.
  3. Run all 15 models plus the ensemble on the rest (run_all_models, which
     ranks them on its own backtest inside the training data) and let
     select_best() pick one, as the app does.
  4. Score every model's forecast on the held-out H periods with MASE
     (scaled by the in-sample seasonal-naive error, as in the paper).

Results are appended to research/results/full_datasets/series_results.jsonl
as each series finishes, so an interrupted run resumes where it stopped.
Then run benchmarks/full_dataset_report.py to build the summary and charts.

Run from backend/ with the virtualenv (takes about an hour):

    ./venv/bin/python benchmarks/full_dataset_benchmark.py \\
        --dmart ../DMart_sample_data.csv \\
        --walmart uploads/<id>_Walmart_Sales.csv \\
        --avocado uploads/<id>_avocado.csv \\
        --rossmann <kaggle>/rossmann-store-sales/train.csv \\
        --favorita <kaggle>/store-sales-time-series-forecasting/train.csv \\
        --storeitem <kaggle>/demand-forecasting-kernels-only/train.csv
"""
from __future__ import annotations

import argparse
import json
import logging
import multiprocessing as mp
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

BACKEND = Path(__file__).resolve().parents[1]
# The app version under test. Default: this checkout. Set DEMANDSENSE_CODE_ROOT
# to another version's backend/ folder (e.g. a worktree of the v0.1 commit) to
# run that version's preprocess / run_all_models / select_best instead. The
# scoring below is defined in this file so every version is scored the same way.
CODE_ROOT = Path(os.environ.get("DEMANDSENSE_CODE_ROOT", BACKEND)).resolve()
sys.path.insert(0, str(CODE_ROOT))

from models.sarima_model import _infer_seasonal_period  # noqa: E402  (identical in v0.1 and v0.2)
from services.best_model import select_best  # noqa: E402
from services.model_runner import run_all_models  # noqa: E402
from services.preprocessor import preprocess  # noqa: E402

# Ground truth for scoring. Each version prepares its own training data, but
# every version is scored against the same held-out values and the same MASE
# scale: the series as this checkout's preprocess() builds it (dates parsed,
# rows totalled per period — averaged for prices — and no outlier capping).
# v0.1's preprocess() caps outliers (IQR x 2.5) on the whole series and sums
# AveragePrice across regions; scoring it against its own prepared series would
# move the test values and the MASE scale with it.
if CODE_ROOT == BACKEND.resolve():
    reference_preprocess = preprocess
else:
    import importlib.util  # noqa: E402

    _spec = importlib.util.spec_from_file_location("reference_preprocessor", BACKEND / "services" / "preprocessor.py")
    _ref = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_ref)
    reference_preprocess = _ref.preprocess


# ── Scoring (copied from benchmarks/selection_benchmark.py and v0.2's
#    model_runner._season_for_mase, so it does not depend on the version under test)

def seasonal_naive_mae(train: np.ndarray, season: int) -> float:
    if len(train) > season:
        diffs = np.abs(train[season:] - train[:-season])
    elif len(train) > 1:
        diffs = np.abs(np.diff(train))
    else:
        return 1e-6
    denom = float(np.mean(diffs)) if diffs.size else 0.0
    return denom if denom > 1e-9 else 1e-6


def mase(actual: np.ndarray, predicted: np.ndarray, denom: float) -> float:
    if len(actual) == 0 or len(predicted) == 0:
        return float("inf")
    n = min(len(actual), len(predicted))
    return float(np.mean(np.abs(actual[:n] - predicted[:n])) / denom)


def rmse(actual: np.ndarray, predicted: np.ndarray) -> float:
    if len(actual) == 0 or len(predicted) == 0:
        return float("inf")
    n = min(len(actual), len(predicted))
    return float(np.sqrt(np.mean((actual[:n] - predicted[:n]) ** 2)))


def _season_for_mase(series: pd.Series) -> int:
    m = _infer_seasonal_period(series)
    return m if 1 < m < len(series) // 2 else 1

OUT_DIR = BACKEND.parent / "research" / "results" / "full_datasets"
HORIZON = {"daily": 30, "weekly": 13}


@dataclass
class Job:
    dataset: str
    target: str
    group_col: str | None
    group_value: str | None  # None = the whole dataset

    @property
    def key(self) -> str:
        return f"{self.dataset}|{self.target}|{self.group_col}={self.group_value}"


def _jobs(frames: dict[str, pd.DataFrame]) -> list[Job]:
    jobs: list[Job] = []
    if "DMart" in frames:
        cats = sorted(frames["DMart"]["ProductCategory"].dropna().astype(str).unique())
        for target in ("Quantity", "Total"):
            jobs.append(Job("DMart", target, None, None))
            jobs += [Job("DMart", target, "ProductCategory", c) for c in cats]
    if "Walmart" in frames:
        jobs.append(Job("Walmart", "Weekly_Sales", None, None))
        stores = sorted(frames["Walmart"]["Store"].dropna().astype(int).unique())
        jobs += [Job("Walmart", "Weekly_Sales", "Store", str(s)) for s in stores]
    if "Avocado" in frames:
        # No whole-file total: the file already has a TotalUS region, and
        # adding it to the regions and states would count sales several times.
        regions = sorted(frames["Avocado"]["region"].dropna().astype(str).unique())
        jobs += [Job("Avocado", "Total Volume", "region", r) for r in regions]
        jobs.append(Job("Avocado", "AveragePrice", "region", "TotalUS"))
    # Kaggle datasets: the whole-file total, store totals, and 200 series
    # drawn at random (seed 42, per dataset) from the finest level of the file.
    if "Rossmann" in frames:
        # Store is the finest level in Rossmann (no items), so the 200 random
        # series are 200 of the 1,115 stores.
        jobs.append(Job("Rossmann", "Sales", None, None))
        stores = sorted(frames["Rossmann"]["Store"].unique(), key=int)
        jobs += [Job("Rossmann", "Sales", "Store", s) for s in sorted(np.random.default_rng(SEED).choice(stores, N_RANDOM, replace=False), key=int)]
    if "Favorita" in frames:
        f = frames["Favorita"]
        jobs.append(Job("Favorita", "sales", None, None))
        jobs += [Job("Favorita", "sales", "store_nbr", s) for s in sorted(f["store_nbr"].unique(), key=int)]
        combos = sorted(f["store_family"].unique())
        jobs += [Job("Favorita", "sales", "store_family", c) for c in sorted(np.random.default_rng(SEED).choice(combos, N_RANDOM, replace=False))]
    if "StoreItem" in frames:
        f = frames["StoreItem"]
        jobs.append(Job("StoreItem", "sales", None, None))
        jobs += [Job("StoreItem", "sales", "store", s) for s in sorted(f["store"].unique(), key=int)]
        combos = sorted(f["store_item"].unique())
        jobs += [Job("StoreItem", "sales", "store_item", c) for c in sorted(np.random.default_rng(SEED).choice(combos, N_RANDOM, replace=False))]
    return jobs


SEED = 42
N_RANDOM = 200
DATE_COL = {"DMart": "Date", "Walmart": "Date", "Avocado": "Date",
            "Rossmann": "Date", "Favorita": "date", "StoreItem": "date"}


def _subset(job: Job, df: pd.DataFrame) -> pd.DataFrame:
    return df if job.group_col is None else df[df[job.group_col].astype(str) == str(job.group_value)]


def _run(job: Job, sub: pd.DataFrame) -> dict:
    t0 = time.time()
    series, report = preprocess(sub, date_col=DATE_COL[job.dataset], target_col=job.target)
    freq = report.get("inferred_frequency", "")
    tier = "weekly" if str(freq).startswith("W") else "daily"
    h = HORIZON[tier]
    train, test = series.iloc[:-h], series.iloc[-h:]
    if reference_preprocess is preprocess:
        truth = series
    else:
        truth, _ = reference_preprocess(sub, date_col=DATE_COL[job.dataset], target_col=job.target)
    if not truth.index.equals(series.index):
        raise ValueError("version's prepared series has different dates from the reference")
    true_train, true_test = truth.iloc[:-h], truth.iloc[-h:]

    results, info = run_all_models(train, forecast_horizon=h)
    for r in results:
        r.pop("backtest_forecasts", None)
    best = select_best(results, series=train)

    m = _season_for_mase(true_train)
    denom = seasonal_naive_mae(true_train.to_numpy(dtype=float), m)
    actual = true_test.to_numpy(dtype=float)
    per_model, forecasts = [], {}
    for r in results:
        fc = r.get("forecast")
        if r.get("status") != "success" or not fc or len(fc) < h:
            per_model.append({"model": r.get("model_name"), "status": r.get("status", "failed")})
            continue
        fc = np.asarray(fc[:h], dtype=float)
        forecasts[r["model_name"]] = [float(x) for x in fc]
        per_model.append({
            "model": r["model_name"], "status": "success",
            "backtest_mase": r.get("mase"),
            "internal_rmse": r.get("rmse"),  # what v0.1 ranks on (each model's own validation)
            "heldout_mase": mase(actual, fc, denom),
            "heldout_rmse": rmse(actual, fc),
            "train_time_sec": r.get("train_time_sec"),
        })
    ok = [p for p in per_model if p["status"] == "success" and np.isfinite(p["heldout_mase"])]
    by_name = {p["model"]: p for p in ok}
    chosen = by_name.get(best.get("best_model_name"))
    chosen_fc = forecasts.get(best.get("best_model_name"))
    oracle = min(ok, key=lambda p: p["heldout_mase"]) if ok else None
    snaive = by_name.get("SeasonalNaive")
    if snaive is None:
        # Versions without a SeasonalNaive model (v0.1): score the same baseline
        # directly — repeat the last season of the training data.
        tr = true_train.to_numpy(dtype=float)
        base = np.resize(tr[-m:], h) if m > 1 else np.repeat(tr[-1], h)
        snaive = {"heldout_mase": mase(actual, base, denom)}
    return {
        "key": job.key, "dataset": job.dataset, "target": job.target,
        "group_col": job.group_col, "group_value": job.group_value,
        "rows_in_file": int(len(sub)),
        "periods": int(len(series)), "frequency": tier, "season": int(m), "horizon": h,
        "train_start": str(train.index[0].date()), "train_end": str(train.index[-1].date()),
        "test_start": str(test.index[0].date()), "test_end": str(test.index[-1].date()),
        "warnings": report.get("warnings", []),
        # Points where the version's own prepared series differs from the truth
        # (e.g. outliers capped by v0.1); 0 for v0.2.
        "train_points_altered": int((~np.isclose(train.to_numpy(float), true_train.to_numpy(float), rtol=1e-9, equal_nan=True)).sum()),
        "test_points_altered": int((~np.isclose(test.to_numpy(float), true_test.to_numpy(float), rtol=1e-9, equal_nan=True)).sum()),
        "actual": [float(x) for x in actual],
        "selected_forecast": chosen_fc,
        "models_ok": len(ok), "models_total": len(per_model),
        "selected_model": best.get("best_model_name"),
        "selected_backtest_mase": chosen.get("backtest_mase") if chosen else None,
        "selected_internal_rmse": chosen.get("internal_rmse") if chosen else None,
        "selected_heldout_mase": chosen.get("heldout_mase") if chosen else None,
        "seasonal_naive_heldout_mase": snaive.get("heldout_mase") if snaive else None,
        "oracle_model": oracle["model"] if oracle else None,
        "oracle_heldout_mase": oracle["heldout_mase"] if oracle else None,
        "models": per_model,
        "run_info": {k: info.get(k) for k in ("evaluation", "backtest_origins", "backtest_horizon", "row_count",
                                              "original_row_count", "training_window_truncated",
                                              "dl_skipped", "frequency_tier")},
        "seconds": round(time.time() - t0, 1),
    }


def _child(conn, job: Job, sub: pd.DataFrame) -> None:
    """Run one series in its own process and hard-exit afterwards. v0.1 runs
    models in threads and abandons (but cannot kill) any that time out; a fresh
    process per series stops those threads slowing down the next series."""
    try:
        rec = _run(job, sub)
    except Exception as e:  # noqa: BLE001
        rec = {"error": str(e)}
    conn.send(_clean(rec))
    conn.close()
    os._exit(0)


def _run_isolated(job: Job, sub: pd.DataFrame, timeout: float) -> dict:
    ctx = mp.get_context("spawn")
    parent, child = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(child, job, sub))
    proc.start()
    child.close()
    if parent.poll(timeout):
        rec = parent.recv()
    else:
        rec = {"error": f"series did not finish within {timeout:.0f}s"}
    proc.kill()
    proc.join()
    if "error" in rec:
        raise RuntimeError(rec["error"])
    return rec


def _clean(o):
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return float(o) if np.isfinite(o) else None
    if isinstance(o, np.integer):
        return int(o)
    return o


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dmart", type=Path)
    ap.add_argument("--walmart", type=Path)
    ap.add_argument("--avocado", type=Path)
    ap.add_argument("--rossmann", type=Path, help="Kaggle rossmann-store-sales/train.csv")
    ap.add_argument("--favorita", type=Path, help="Kaggle store-sales-time-series-forecasting/train.csv")
    ap.add_argument("--storeitem", type=Path, help="Kaggle demand-forecasting-kernels-only/train.csv")
    ap.add_argument("--shard", default="0/1",
                    help="i/n: run only every n-th series starting at i (0-based), to split one run "
                         "across machines. The series list is the same on every machine.")
    ap.add_argument("--label", default="v0.2", help="Version label stored in every record")
    ap.add_argument("--isolate", action="store_true",
                    help="Run each series in a fresh process (needed for v0.1's thread-based runner)")
    ap.add_argument("--series-timeout", type=float, default=1200)
    ap.add_argument("--dmart-daily", type=Path,
                    help="DMart already totalled per day and category (Date as YYYY-MM-DD); gives the same series")
    ap.add_argument("--out", type=Path, default=OUT_DIR / "series_results.jsonl")
    args = ap.parse_args()
    logging.basicConfig(level=logging.WARNING)

    frames = {}
    for name, path in (("DMart", args.dmart), ("Walmart", args.walmart), ("Avocado", args.avocado)):
        if path:
            frames[name] = pd.read_csv(path)
            print(f"Loaded {name}: {len(frames[name]):,} rows from {path}", flush=True)
    if args.dmart_daily:
        frames["DMart"] = pd.read_csv(args.dmart_daily)
        print(f"Loaded DMart (daily totals): {len(frames['DMart']):,} rows", flush=True)
    elif "DMart" in frames:
        # DMart is a POS export with minute timestamps ("31-12-2023 15:41").
        # The committed preprocess() would model it minute by minute and the
        # models would see only the last 2,000 minutes (~33 hours). Total it
        # per calendar day instead — what a retailer forecasts, and what the
        # pending resolve_frequency() fix in preprocessor.py does.
        d = frames["DMart"]
        d["Date"] = pd.to_datetime(d["Date"], format="%d-%m-%Y %H:%M").dt.strftime("%Y-%m-%d")
        print(f"DMart: {len(d):,} transactions over {d['Date'].nunique()} days, totalled per day", flush=True)
    # Kaggle files: keep only the columns needed, with group keys as strings.
    # Rossmann keeps closed days (Sales = 0) as they are in the file.
    if args.rossmann:
        d = pd.read_csv(args.rossmann, usecols=["Store", "Date", "Sales"], dtype={"Store": str})
        frames["Rossmann"] = d
        print(f"Loaded Rossmann: {len(d):,} rows, {d['Store'].nunique()} stores", flush=True)
    if args.favorita:
        d = pd.read_csv(args.favorita, usecols=["date", "store_nbr", "family", "sales"], dtype={"store_nbr": str})
        d["store_family"] = d["store_nbr"] + " / " + d["family"]
        frames["Favorita"] = d
        print(f"Loaded Favorita: {len(d):,} rows, {d['store_family'].nunique()} store x family series", flush=True)
    if args.storeitem:
        d = pd.read_csv(args.storeitem, dtype={"store": str, "item": str})
        d["store_item"] = d["store"] + " / " + d["item"]
        frames["StoreItem"] = d
        print(f"Loaded Store Item: {len(d):,} rows, {d['store_item'].nunique()} store x item series", flush=True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if args.out.exists():
        done = {json.loads(line)["key"] for line in args.out.read_text().splitlines() if line.strip()}
    shard, n_shards = (int(x) for x in args.shard.split("/"))
    all_jobs = _jobs(frames)
    jobs = [j for k, j in enumerate(all_jobs) if k % n_shards == shard and j.key not in done]
    print(f"{len(all_jobs)} series in total; shard {shard}/{n_shards}: "
          f"{len(done)} already done, {len(jobs)} to run", flush=True)

    for i, job in enumerate(jobs, 1):
        try:
            sub = _subset(job, frames[job.dataset])
            rec = _run_isolated(job, sub, args.series_timeout) if args.isolate else _run(job, sub)
            rec["version"] = args.label
        except Exception as e:  # keep going; record the failure
            rec = {"key": job.key, "dataset": job.dataset, "target": job.target, "version": args.label,
                   "group_col": job.group_col, "group_value": job.group_value, "error": str(e)}
        with args.out.open("a") as f:
            f.write(json.dumps(_clean(rec)) + "\n")
        sel = rec.get("selected_heldout_mase")
        print(f"[{i}/{len(jobs)}] {job.key}: "
              + (f"{rec['selected_model']} held-out MASE {sel:.3f} "
                 f"(seasonal naive {rec['seasonal_naive_heldout_mase'] or float('nan'):.3f}) in {rec['seconds']}s"
                 if sel is not None else f"ERROR {rec.get('error')}"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
