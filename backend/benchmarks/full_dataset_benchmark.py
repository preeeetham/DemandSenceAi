"""Run DemandSense's full forecasting pipeline on every series of the DMart,
Walmart and Avocado datasets — all rows, every store / region / category —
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
        --avocado uploads/<id>_avocado.csv
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from benchmarks.selection_benchmark import mase, rmse, seasonal_naive_mae  # noqa: E402
from services.best_model import select_best  # noqa: E402
from services.model_runner import _season_for_mase, run_all_models  # noqa: E402
from services.preprocessor import preprocess  # noqa: E402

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
    return jobs


DATE_COL = {"DMart": "Date", "Walmart": "Date", "Avocado": "Date"}


def _run(job: Job, df: pd.DataFrame) -> dict:
    t0 = time.time()
    sub = df if job.group_col is None else df[df[job.group_col].astype(str) == job.group_value]
    series, report = preprocess(sub, date_col=DATE_COL[job.dataset], target_col=job.target)
    freq = report.get("inferred_frequency", "")
    tier = "weekly" if str(freq).startswith("W") else "daily"
    h = HORIZON[tier]
    train, test = series.iloc[:-h], series.iloc[-h:]

    results, info = run_all_models(train, forecast_horizon=h)
    for r in results:
        r.pop("backtest_forecasts", None)
    best = select_best(results, series=train)

    m = _season_for_mase(train)
    denom = seasonal_naive_mae(train.to_numpy(dtype=float), m)
    actual = test.to_numpy(dtype=float)
    per_model = []
    for r in results:
        fc = r.get("forecast")
        if r.get("status") != "success" or not fc or len(fc) < h:
            per_model.append({"model": r.get("model_name"), "status": r.get("status", "failed")})
            continue
        fc = np.asarray(fc[:h], dtype=float)
        per_model.append({
            "model": r["model_name"], "status": "success",
            "backtest_mase": r.get("mase"),
            "heldout_mase": mase(actual, fc, denom),
            "heldout_rmse": rmse(actual, fc),
            "train_time_sec": r.get("train_time_sec"),
        })
    ok = [p for p in per_model if p["status"] == "success" and np.isfinite(p["heldout_mase"])]
    by_name = {p["model"]: p for p in ok}
    chosen = by_name.get(best.get("best_model_name"))
    oracle = min(ok, key=lambda p: p["heldout_mase"]) if ok else None
    snaive = by_name.get("SeasonalNaive")
    return {
        "key": job.key, "dataset": job.dataset, "target": job.target,
        "group_col": job.group_col, "group_value": job.group_value,
        "rows_in_file": int(len(sub)),
        "periods": int(len(series)), "frequency": tier, "season": int(m), "horizon": h,
        "train_start": str(train.index[0].date()), "train_end": str(train.index[-1].date()),
        "test_start": str(test.index[0].date()), "test_end": str(test.index[-1].date()),
        "warnings": report.get("warnings", []),
        "models_ok": len(ok), "models_total": len(per_model),
        "selected_model": best.get("best_model_name"),
        "selected_backtest_mase": chosen.get("backtest_mase") if chosen else None,
        "selected_heldout_mase": chosen.get("heldout_mase") if chosen else None,
        "seasonal_naive_heldout_mase": snaive.get("heldout_mase") if snaive else None,
        "oracle_model": oracle["model"] if oracle else None,
        "oracle_heldout_mase": oracle["heldout_mase"] if oracle else None,
        "models": per_model,
        "run_info": {k: info.get(k) for k in ("evaluation", "backtest_origins", "backtest_horizon",
                                              "row_count", "original_row_count", "training_window_truncated")},
        "seconds": round(time.time() - t0, 1),
    }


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
    ap.add_argument("--out", type=Path, default=OUT_DIR / "series_results.jsonl")
    args = ap.parse_args()
    logging.basicConfig(level=logging.WARNING)

    frames = {}
    for name, path in (("DMart", args.dmart), ("Walmart", args.walmart), ("Avocado", args.avocado)):
        if path:
            frames[name] = pd.read_csv(path)
            print(f"Loaded {name}: {len(frames[name]):,} rows from {path}", flush=True)
    if "DMart" in frames:
        # DMart is a POS export with minute timestamps ("31-12-2023 15:41").
        # The committed preprocess() would model it minute by minute and the
        # models would see only the last 2,000 minutes (~33 hours). Total it
        # per calendar day instead — what a retailer forecasts, and what the
        # pending resolve_frequency() fix in preprocessor.py does.
        d = frames["DMart"]
        d["Date"] = pd.to_datetime(d["Date"], format="%d-%m-%Y %H:%M").dt.strftime("%Y-%m-%d")
        print(f"DMart: {len(d):,} transactions over {d['Date'].nunique()} days, totalled per day", flush=True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if args.out.exists():
        done = {json.loads(line)["key"] for line in args.out.read_text().splitlines() if line.strip()}
    jobs = [j for j in _jobs(frames) if j.key not in done]
    print(f"{len(done)} series already done, {len(jobs)} to run", flush=True)

    for i, job in enumerate(jobs, 1):
        try:
            rec = _run(job, frames[job.dataset])
        except Exception as e:  # keep going; record the failure
            rec = {"key": job.key, "dataset": job.dataset, "target": job.target,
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
