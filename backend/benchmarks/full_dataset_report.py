"""Summarise research/results/full_datasets/*.jsonl (series_results.jsonl for
DMart, Walmart and Avocado; kaggle_*.jsonl for Rossmann, Favorita and Store
Item, all written by full_dataset_benchmark.py) into results.md, summary.json
and charts.

    ./venv/bin/python benchmarks/full_dataset_report.py
"""
from __future__ import annotations

import json
import math
import statistics as st
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
DIR = REPO / "research" / "results" / "full_datasets"
IMG = DIR / "images"

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"  # validated all-pairs (dataviz palette)
GRAY, INK, INK_2, GRID = "#9c9c9c", "#191919", "#666666", "#e5e5e5"
# Only three hues pass the all-pairs check, so colour shows the kind of series
# (whole-file / store / region totals vs single item or family) and the row
# label or marker shows the dataset.
AGG, ITEM = BLUE, ORANGE
MARKER = {"DMart": "o", "Walmart": "s", "Avocado": "D", "Rossmann": "^", "Favorita": "v", "StoreItem": "P"}
ITEM_LEVEL = {"store_family", "store_item"}


def kind_color(r):
    return ITEM if r.get("group_col") in ITEM_LEVEL else AGG

MODEL_LABEL = {
    "Ensemble": "Ensemble (top 3)", "ExponentialSmoothing": "Exp. smoothing", "HoltWinters": "Holt-Winters",
    "CrostonSBA": "Croston (SBA)", "RandomForest": "Random forest", "MovingAverage": "Moving average",
    "SeasonalNaive": "Seasonal naive",
}

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "axes.titlecolor": INK,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": INK_2, "ytick.color": INK, "xtick.labelsize": 9, "ytick.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})


def label(m):
    return MODEL_LABEL.get(m, m)


def group_name(r):
    if r["dataset"] == "DMart":
        return f"DMart · {'quantity' if r['target'] == 'Quantity' else 'revenue'}"
    if r["dataset"] == "Avocado":
        return "Avocado · average price" if r["target"] == "AveragePrice" else "Avocado · volume"
    if r["dataset"] == "Rossmann":
        return "Rossmann · total + stores"
    if r["dataset"] == "Favorita":
        return "Favorita · store × family" if r["group_col"] == "store_family" else "Favorita · total + stores"
    if r["dataset"] == "StoreItem":
        return "Store Item · store × item" if r["group_col"] == "store_item" else "Store Item · total + stores"
    return "Walmart · weekly sales"


ORDER = ["DMart · quantity", "DMart · revenue", "Walmart · weekly sales", "Avocado · volume", "Avocado · average price",
         "Rossmann · total + stores", "Favorita · total + stores", "Favorita · store × family",
         "Store Item · total + stores", "Store Item · store × item"]


def series_name(r):
    if r["group_value"] is None:
        return "All rows (total)"
    return f"{r['group_col']} {r['group_value']}"


def geomean(xs):
    xs = [x for x in xs if x and x > 0]
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else None


def summarise(rows):
    sel = [r["selected_heldout_mase"] for r in rows]
    sn = [r["seasonal_naive_heldout_mase"] for r in rows]
    orc = [r["oracle_heldout_mase"] for r in rows]
    bt = [r["selected_backtest_mase"] for r in rows if r.get("selected_backtest_mase") is not None]
    beats = sum(1 for a, b in zip(sel, sn) if b is not None and a < b)
    return {
        "series": len(rows),
        "rows_used": sum(r["rows_in_file"] for r in rows if r["group_value"] is not None) or sum(r["rows_in_file"] for r in rows),
        "median_selected": st.median(sel), "geomean_selected": geomean(sel),
        "median_seasonal_naive": st.median([x for x in sn if x is not None]),
        "median_oracle": st.median(orc),
        "median_selected_backtest": st.median(bt) if bt else None,
        "beats_seasonal_naive": beats, "below_1": sum(1 for x in sel if x < 1),
        "picked_best_possible": sum(1 for r in rows if r["selected_model"] == r["oracle_model"]),
        "median_seconds": st.median(r["seconds"] for r in rows),
    }


def _note(fig, text):
    fig.text(0.01, 0.01, text, color=INK_2, fontsize=8, ha="left", va="bottom")


def _save(fig, name):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / name, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def chart_distribution(groups):
    names = list(groups)
    fig, ax = plt.subplots(figsize=(8.6, 0.75 * len(names) + 1.8))
    rng = np.random.default_rng(0)
    for i, g in enumerate(names):
        rows = groups[g]
        ds, col = rows[0]["dataset"], kind_color(rows[-1])
        vals = np.array([r["selected_heldout_mase"] for r in rows])
        jitter = rng.uniform(-0.18, 0.18, len(vals)) if len(vals) > 1 else np.zeros(1)
        ax.scatter(np.clip(vals, 0, 3), i + jitter, s=26, color=col, marker=MARKER[ds],
                   alpha=0.6 if len(vals) > 60 else 0.85, edgecolor="white", linewidth=0.8, zorder=3)
        med, sn = st.median(vals), st.median([r["seasonal_naive_heldout_mase"] for r in rows])
        ax.plot([med, med], [i - 0.32, i + 0.32], color=INK, lw=2, zorder=4)
        ax.plot([sn, sn], [i - 0.32, i + 0.32], color=INK_2, lw=1.4, ls=(0, (2, 2)), zorder=4)
        ax.text(3.08, i, f"median {med:.2f}  ·  naive {sn:.2f}  ·  n={len(vals)}", va="center", fontsize=8, color=INK_2)
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlim(0, 3)
    ax.axvline(1, color=GRID, lw=1.2, zorder=1)
    ax.set_xlabel("Held-out MASE of the model DemandSense selected (lower is better; values above 3 shown at 3)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.legend([plt.Line2D([], [], color=INK, lw=2), plt.Line2D([], [], color=INK_2, lw=1.4, ls=(0, (2, 2))),
               plt.Line2D([], [], color=AGG, marker="o", lw=0), plt.Line2D([], [], color=ITEM, marker="o", lw=0)],
              ["Median, selected model", "Median, seasonal naive", "Total / store / region / category", "Single item or family in a store"],
              loc="upper center", bbox_to_anchor=(0.5, -0.06 - 0.25 / len(names)), ncol=2, frameon=False, fontsize=8.5)
    ax.set_title("Every series, scored on held-out data the models never saw", pad=10)
    _note(fig, "Each dot is one series. Test window: last 30 days (daily) or 13 weeks (weekly).")
    fig.subplots_adjust(bottom=0.13 + 0.3 / len(names), right=0.78)
    _save(fig, "fig1_heldout_mase_by_dataset.png")


def chart_vs_naive(rows):
    fig, ax = plt.subplots(figsize=(6.6, 6.2))
    lim = 3.0
    ax.plot([0, lim], [0, lim], color=INK_2, lw=1, ls=(0, (4, 3)), zorder=1)
    for name, col, item in (("Total / store / region / category", AGG, False), ("Single item or family in a store", ITEM, True)):
        pts = [(r["seasonal_naive_heldout_mase"], r["selected_heldout_mase"]) for r in rows
               if (r.get("group_col") in ITEM_LEVEL) == item]
        if not pts:
            continue
        x, y = zip(*pts)
        ax.scatter(np.clip(x, 0, lim), np.clip(y, 0, lim), s=22, color=col, alpha=0.65,
                   edgecolor="white", linewidth=0.6, label=f"{name} ({len(pts)})", zorder=3)
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_aspect("equal")
    ax.text(lim * 0.97, lim * 0.06, "Below the line:\nDemandSense beat\nseasonal naive", ha="right", fontsize=8.5, color=INK_2)
    ax.set_xlabel("Seasonal-naive held-out MASE")
    ax.set_ylabel("Selected model held-out MASE")
    ax.grid(color=GRID, lw=0.8, zorder=0)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    win = sum(1 for r in rows if r["selected_heldout_mase"] < r["seasonal_naive_heldout_mase"])
    ax.set_title(f"Beats seasonal naive on {win} of {len(rows)} series", pad=10)
    _note(fig, "Same held-out window for both. Values above 3 shown at 3.")
    fig.subplots_adjust(bottom=0.12)
    _save(fig, "fig2_selected_vs_seasonal_naive.png")


def chart_models(model_stats):
    items = sorted(model_stats.items(), key=lambda kv: kv[1]["median"])
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    for i, (m, s) in enumerate(items):
        ax.barh(i, s["median"], height=0.6, color=BLUE if m == "Ensemble" else "#84b9f3", zorder=2)
        ax.text(s["median"] + 0.02, i, f"{s['median']:.2f}   best on {s['oracle']} · chosen {s['selected']}",
                va="center", fontsize=8, color=INK, zorder=3,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_yticks(range(len(items)), [label(m) for m, _ in items])
    ax.invert_yaxis()
    ax.set_xlim(0, max(s["median"] for _, s in items) * 1.55)
    ax.set_xlabel("Median held-out MASE across all series (lower is better; below 1 beats the in-sample seasonal-naive error)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Model leaderboard across every series", pad=10)
    _note(fig, "'best on' = series where the model had the lowest held-out MASE; "
               "'chosen' = series where DemandSense selected it.")
    fig.subplots_adjust(bottom=0.13)
    _save(fig, "fig3_model_leaderboard.png")


def fmt(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def main():
    files = [DIR / "series_results.jsonl"] + sorted(DIR.glob("kaggle_*.jsonl"))
    rows_all = [json.loads(l) for f in files if f.exists() for l in f.read_text().splitlines() if l.strip()]
    errors = [r for r in rows_all if "error" in r or r.get("selected_heldout_mase") is None]
    rows = [r for r in rows_all if r not in errors]

    groups = defaultdict(list)
    for r in rows:
        groups[group_name(r)].append(r)
    groups = {g: groups[g] for g in ORDER if g in groups}

    model_vals = defaultdict(list)
    oracle_c, sel_c = Counter(r["oracle_model"] for r in rows), Counter(r["selected_model"] for r in rows)
    for r in rows:
        for m in r["models"]:
            if m.get("status") == "success" and m.get("heldout_mase") is not None:
                model_vals[m["model"]].append(m["heldout_mase"])
    model_stats = {m: {"median": st.median(v), "series": len(v), "oracle": oracle_c[m], "selected": sel_c[m]}
                   for m, v in model_vals.items()}

    summary = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "overall": summarise(rows),
        "by_source": {k: summarise(v) for k, v in (
            ("DMart, Walmart, Avocado", [r for r in rows if r["dataset"] in ("DMart", "Walmart", "Avocado")]),
            ("Kaggle: Rossmann, Favorita, Store Item", [r for r in rows if r["dataset"] in ("Rossmann", "Favorita", "StoreItem")]),
        ) if v},
        "by_dataset": {g: summarise(v) for g, v in groups.items()},
        "by_model": model_stats,
        "errors": [{"key": e["key"], "error": e.get("error")} for e in errors],
    }
    (DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    chart_distribution(groups)
    chart_vs_naive(rows)
    chart_models(model_stats)

    o = summary["overall"]
    L = [
        "# DemandSense on six full retail datasets",
        "",
        f"Generated {summary['generated_utc']} by `backend/benchmarks/full_dataset_report.py` from "
        "`series_results.jsonl` and `kaggle_*.jsonl` (written by `full_dataset_benchmark.py`). Do not edit by hand.",
        "",
        "## What was run",
        "",
        "- **Every row of every file.** DMart: 1,000,000 POS transactions. Walmart: 6,435 rows (45 stores × 143 weeks). "
        "Avocado: 18,249 rows (54 regions × 2 types × 169 weeks).",
        "- **Three large Kaggle retail datasets, every row loaded.** "
        "[Rossmann Store Sales](https://www.kaggle.com/competitions/rossmann-store-sales): 1,017,209 rows, 1,115 German "
        "drugstores × 942 days (2013-01-01 to 2015-07-31). "
        "[Store Sales – Favorita](https://www.kaggle.com/competitions/store-sales-time-series-forecasting): 3,000,888 rows, "
        "54 Ecuadorian stores × 33 product families × 1,684 days (2013–2017). "
        "[Store Item Demand](https://www.kaggle.com/competitions/demand-forecasting-kernels-only): 913,000 rows, 10 stores × "
        "50 items × 1,826 days (2013–2017).",
        "- **Kaggle series.** For each dataset: the whole-file total, every store total (Favorita 54, Store Item 10), and "
        "200 series drawn at random with a fixed seed (42) from the finest level: Favorita store × family, Store Item "
        "store × item. Rossmann has no items, so its 200 random series are 200 of the 1,115 stores. Rossmann's closed "
        "days are kept as zero sales, as they are in the file.",
        "- **Every series of the first three.** DMart: the whole-store total and each of the 5 product categories, for quantity and for "
        "revenue. Walmart: the all-store total and each of the 45 stores. Avocado: total volume for each of the 54 regions "
        "(including TotalUS), and the TotalUS average price.",
        "- **The app's own pipeline.** Each series goes through `preprocess()`, then all 15 models plus the ensemble are "
        "trained and ranked on the app's backtest, and `select_best()` picks one, as `POST /forecast` does.",
        "- **A real test.** The last 30 days (daily data) or 13 weeks (weekly data) were held back before training and "
        "used only for scoring. MASE below 1 means better than the in-sample seasonal-naive error; the seasonal-naive "
        "*model* is also scored on the same held-out window as a baseline.",
        "- **DMart dates.** DMart has minute timestamps. The committed preprocessing would model it minute by minute, and "
        "the models would see only the last 2,000 minutes (about 33 hours). The benchmark totals DMart per calendar day "
        "instead (740 days), which is what the pending `resolve_frequency()` fix does.",
        "",
        "## Headline",
        "",
        f"- **{o['series']} series** forecast and scored on held-out data.",
        f"- The selected model beat the seasonal-naive forecast on **{o['beats_seasonal_naive']} of {o['series']}** series "
        f"({100 * o['beats_seasonal_naive'] / o['series']:.0f}%).",
        f"- Median held-out MASE: **{fmt(o['median_selected'])}** for the selected model, against "
        f"{fmt(o['median_seasonal_naive'])} for seasonal naive and {fmt(o['median_oracle'])} for the best model in "
        "hindsight (unachievable floor).",
        f"- DemandSense picked the model that turned out best on the test window in {o['picked_best_possible']} of "
        f"{o['series']} series.",
        f"- Median time per series (all 16 models, backtest included): {o['median_seconds']:.0f} s.",
        "",
        "| Source | Series | Median MASE, selected | Median, seasonal naive | Median, best in hindsight | Beats seasonal naive |",
        "|---|---|---|---|---|---|",
    ]
    for k, s in summary["by_source"].items():
        L.append(f"| {k} | {s['series']} | {fmt(s['median_selected'])} | {fmt(s['median_seasonal_naive'])} | "
                 f"{fmt(s['median_oracle'])} | {s['beats_seasonal_naive']} of {s['series']} ({100 * s['beats_seasonal_naive'] / s['series']:.0f}%) |")
    L += [
        "",
        "![Held-out MASE of every series, by dataset](images/fig1_heldout_mase_by_dataset.png)",
        "",
        "## Results by dataset",
        "",
        "| Dataset | Series | Median MASE, selected | Geo-mean, selected | Median, seasonal naive | Median, best in hindsight | Beats seasonal naive | MASE < 1 | Median backtest MASE, selected |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for g, s in summary["by_dataset"].items():
        L.append(f"| {g} | {s['series']} | {fmt(s['median_selected'])} | {fmt(s['geomean_selected'])} | "
                 f"{fmt(s['median_seasonal_naive'])} | {fmt(s['median_oracle'])} | {s['beats_seasonal_naive']} of {s['series']} | "
                 f"{s['below_1']} of {s['series']} | {fmt(s['median_selected_backtest'])} |")
    L += [
        "",
        "The last column is the score the app shows (its backtest inside the training data). Comparing it with the "
        "held-out median shows how much the in-app score flatters the real accuracy.",
        "",
        "![Selected model vs seasonal naive, per series](images/fig2_selected_vs_seasonal_naive.png)",
        "",
        "## Models across all series",
        "",
        "| Model | Median held-out MASE | Best in hindsight on | Selected on | Series trained |",
        "|---|---|---|---|---|",
    ]
    for m, s in sorted(model_stats.items(), key=lambda kv: kv[1]["median"]):
        L.append(f"| {label(m)} | {fmt(s['median'])} | {s['oracle']} | {s['selected']} | {s['series']} |")
    L += [
        "",
        "![Model leaderboard](images/fig3_model_leaderboard.png)",
        "",
        "## Every series",
        "",
        "| Dataset | Series | Rows | Periods | Test window | Selected | Held-out MASE | Seasonal naive | Best in hindsight | Backtest MASE | Time (s) |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for g, rs in groups.items():
        for r in rs:
            L.append(f"| {g} | {series_name(r)} | {r['rows_in_file']:,} | {r['periods']} | {r['test_start']} – {r['test_end']} | "
                     f"{label(r['selected_model'])} | {fmt(r['selected_heldout_mase'])} | {fmt(r['seasonal_naive_heldout_mase'])} | "
                     f"{label(r['oracle_model'])} ({fmt(r['oracle_heldout_mase'])}) | {fmt(r['selected_backtest_mase'])} | {r['seconds']:.0f} |")
    if errors:
        L += ["", "## Series that failed", ""] + [f"- `{e['key']}`: {e.get('error')}" for e in errors]
    L += [
        "",
        "## Caveats",
        "",
        "- One held-out window per series (the most recent 30 days or 13 weeks). A different window could rank models "
        "differently; the paper's M5 study uses many more series for statistical tests.",
        "- Walmart's 45 stores and Avocado's 54 regions overlap in what they measure (Avocado regions include states, "
        "multi-state regions and TotalUS), so series are not independent.",
        "- **Where it ran.** DMart, Walmart and Avocado ran on a 12-core Mac. The Kaggle series ran on GitHub Actions "
        "(`.github/workflows/kaggle-benchmark.yml`): 20 Linux machines with 4 cores each, every machine running the same "
        "code on the full files and taking every 20th series (`--shard i/20`). Times per series are therefore not "
        "comparable between the two groups.",
        "- **Store Item totals.** Their MASE is above 1 even though they beat the seasonal-naive model by a wide margin "
        "(median 1.59 vs 7.13). MASE divides by the in-sample *weekly* naive error, which is small for these very smooth "
        "series, while the 30-day test window also carries the yearly swing that a weekly naive forecast cannot follow.",
        "- The Kaggle random series are a sample (seed 42): 200 of 1,115 Rossmann stores, 200 of 1,782 Favorita "
        "store × family series and 200 of 500 Store Item store × item series.",
        "- Store Item Demand is widely believed to be synthetic (very regular trend and weekly pattern), so it tests "
        "the pipeline more than real-world messiness.",
        "- DMart was totalled per day by the benchmark (see *What was run*); on the committed code the app does not do "
        "this yet.",
    ]
    (DIR / "results.md").write_text("\n".join(L) + "\n")
    print(f"{len(rows)} series summarised, {len(errors)} failed -> {DIR.relative_to(REPO)}/results.md")


if __name__ == "__main__":
    main()
