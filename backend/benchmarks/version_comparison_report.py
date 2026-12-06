"""Compare DemandSense v0.1 and v0.2 on the same series and the same held-out
windows, from the full-dataset benchmark results:

    v0.2: research/results/full_datasets/series_results.jsonl + kaggle_results.jsonl
    v0.1: research/results/version_comparison/v01_results.jsonl
          (benchmark-v01.yml and benchmark-v01-dmart.yml on GitHub Actions)

Writes research/results/version_comparison/results.md, summary.json and charts.

    ./venv/bin/python benchmarks/version_comparison_report.py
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
from scipy.stats import wilcoxon  # noqa: E402

from full_dataset_report import (  # noqa: E402
    GRID, INK, INK_2, ORDER, _note, fmt, geomean, group_name, label, series_name,
)

REPO = Path(__file__).resolve().parents[2]
FULL = REPO / "research" / "results" / "full_datasets"
DIR = REPO / "research" / "results" / "version_comparison"
IMG = DIR / "images"

V1, V2, NAIVE = "#f47230", "#257de0", "#9c9c9c"  # orange / blue validated pair; gray for the baseline
DL_MODELS = {"RNN", "LSTM", "GRU", "BiLSTM", "CNN1D", "TCN", "Transformer"}

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "axes.titlecolor": INK,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": INK_2, "ytick.color": INK, "xtick.labelsize": 9, "ytick.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})


def _load(paths):
    out = {}
    for p in paths:
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    out[r["key"]] = r
    return out


def _ok(r):
    return r is not None and "error" not in r and r.get("selected_heldout_mase") is not None


def _save(fig, name):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / name, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def chart_groups(stats):
    names = list(stats)
    y = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(8.6, 0.62 * len(names) + 1.6))
    hgt = 0.26
    for off, key, col, lab in ((-hgt, "v01", V1, "v0.1"), (0, "v02", V2, "v0.2"), (hgt, "naive", NAIVE, "Seasonal naive")):
        vals = [stats[n][key] for n in names]
        ax.barh(y + off, vals, height=hgt * 0.92, color=col, label=lab, zorder=2)
        for yi, v in zip(y + off, vals):
            ax.text(v + 0.02, yi, f"{v:.2f}", va="center", fontsize=7.5, color=INK)
    ax.set_yticks(y, [f"{n}  (n={stats[n]['n']})" for n in names])
    ax.invert_yaxis()
    ax.set_xlim(0, max(max(s["v01"], s["v02"], s["naive"]) for s in stats.values()) * 1.15)
    ax.set_xlabel("Median held-out MASE (lower is better)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.1 - 0.2 / len(names)), ncol=3)
    ax.set_title("v0.1 vs v0.2 on the same series and test windows", pad=10)
    _note(fig, "Both versions forecast the same series; the seasonal-naive baseline is scored on the same window.")
    fig.subplots_adjust(bottom=0.16 + 0.3 / len(names))
    _save(fig, "fig1_v01_vs_v02_by_dataset.png")


def chart_paired(pairs, wins):
    fig, ax = plt.subplots(figsize=(6.6, 6.2))
    lim = 3.0
    x = np.clip([a for a, _ in pairs], 0, lim)
    y = np.clip([b for _, b in pairs], 0, lim)
    ax.plot([0, lim], [0, lim], color=INK_2, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.scatter(x, y, s=18, color=V2, alpha=0.55, edgecolor="white", linewidth=0.5, zorder=3)
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_aspect("equal")
    ax.text(lim * 0.97, lim * 0.06, "Below the line:\nv0.2 more accurate", ha="right", fontsize=8.5, color=INK_2)
    ax.text(lim * 0.04, lim * 0.9, "Above the line:\nv0.1 more accurate", ha="left", fontsize=8.5, color=INK_2)
    ax.set_xlabel("v0.1 held-out MASE")
    ax.set_ylabel("v0.2 held-out MASE")
    ax.grid(color=GRID, lw=0.8, zorder=0)
    ax.set_title(f"v0.2 more accurate on {wins} of {len(pairs)} series", pad=10)
    _note(fig, "Each dot is one series. Values above 3 shown at 3.")
    fig.subplots_adjust(bottom=0.12)
    _save(fig, "fig2_paired_series.png")


def chart_v01_models(model_stats):
    items = sorted(model_stats.items(), key=lambda kv: kv[1]["median"])
    fig, ax = plt.subplots(figsize=(8.4, 0.32 * len(items) + 1.6))
    for i, (m, s) in enumerate(items):
        ax.barh(i, s["median"], height=0.6, color=V1 if m in DL_MODELS else "#f9ae86", zorder=2)
        ax.text(s["median"] + 0.02, i, f"{s['median']:.2f}   chosen {s['selected']} · trained on {s['series']}",
                va="center", fontsize=8, color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_yticks(range(len(items)), [label(m) + ("  (deep learning)" if m in DL_MODELS else "") for m, _ in items])
    ax.invert_yaxis()
    ax.set_xlim(0, max(s["median"] for _, s in items) * 1.6)
    ax.set_xlabel("Median held-out MASE across the series where the model trained (lower is better)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.set_title("v0.1's 19 models on held-out data", pad=10)
    _note(fig, "'chosen' = series where v0.1 selected the model (lowest internal validation RMSE).")
    fig.subplots_adjust(bottom=0.1)
    _save(fig, "fig3_v01_model_leaderboard.png")


def main():
    v2 = _load([FULL / "series_results.jsonl", FULL / "kaggle_results.jsonl"])
    v1 = _load([DIR / "v01_results.jsonl"])
    keys = [k for k in v2 if k in v1]
    both = [k for k in keys if _ok(v1[k]) and _ok(v2[k])]
    v1_failed = [k for k in keys if not _ok(v1[k])]
    missing = [k for k in v2 if k not in v1]
    zero_both = sum(1 for k in both if v1[k]["selected_heldout_mase"] == 0 == v2[k]["selected_heldout_mase"])

    groups = defaultdict(list)
    for k in both:
        groups[group_name(v2[k])].append(k)
    groups = {g: groups[g] for g in ORDER if g in groups}

    def block(ks):
        a = [v1[k]["selected_heldout_mase"] for k in ks]
        b = [v2[k]["selected_heldout_mase"] for k in ks]
        nv = [v2[k]["seasonal_naive_heldout_mase"] for k in ks]
        wins = sum(1 for x, y in zip(a, b) if y < x)
        ties = sum(1 for x, y in zip(a, b) if y == x)
        try:
            p = float(wilcoxon(a, b).pvalue) if len(ks) >= 6 else None
        except ValueError:
            p = None
        return {
            "n": len(ks), "v01": st.median(a), "v02": st.median(b), "naive": st.median(nv),
            "v01_geomean": geomean(a), "v02_geomean": geomean(b),
            "v02_wins": wins, "v01_wins": len(ks) - wins - ties, "ties": ties,
            "v01_beats_naive": sum(1 for x, n in zip(a, nv) if x < n),
            "v02_beats_naive": sum(1 for x, n in zip(b, nv) if x < n),
            "wilcoxon_p": p,
            "v01_median_seconds": st.median(v1[k]["seconds"] for k in ks),
        }

    overall = block(both)
    by_group = {g: block(ks) for g, ks in groups.items()}

    vals, sel = defaultdict(list), Counter(v1[k]["selected_model"] for k in both)
    for k in both:
        for m in v1[k]["models"]:
            if m.get("status") == "success" and m.get("heldout_mase") is not None:
                vals[m["model"]].append(m["heldout_mase"])
    model_stats = {m: {"median": st.median(v), "series": len(v), "selected": sel[m]} for m, v in vals.items()}
    dl_sel = sum(c for m, c in sel.items() if m in DL_MODELS)
    dl_trained = sum(1 for k in both if not (v1[k].get("run_info") or {}).get("dl_skipped"))

    summary = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "series_compared": len(both), "v01_failed": v1_failed, "v01_missing": len(missing),
        "overall": overall, "by_dataset": by_group, "v01_models": model_stats,
        "v01_selected_deep_learning": dl_sel, "v01_series_with_deep_learning": dl_trained,
    }
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    chart_groups(by_group)
    chart_paired([(v1[k]["selected_heldout_mase"], v2[k]["selected_heldout_mase"]) for k in both], overall["v02_wins"])
    chart_v01_models(model_stats)

    o = overall
    impr = 100 * (1 - o["v02_geomean"] / o["v01_geomean"])
    pfmt = lambda p: "—" if p is None else ("< 0.001" if p < 0.001 else f"{p:.3f}")  # noqa: E731
    L = [
        "# DemandSense v0.1 vs v0.2 on six full retail datasets",
        "",
        f"Generated {summary['generated_utc']} by `backend/benchmarks/version_comparison_report.py`. Do not edit by hand.",
        "",
        "## What was compared",
        "",
        "- **v0.1** is commit `5675f1c`, the last commit before the v0.2 rewrite. It trains 19 models (statistical, "
        "machine-learning and 7 deep-learning models: RNN, LSTM, GRU, BiLSTM, CNN1D, TCN, Transformer) in threads and "
        "picks the one with the lowest RMSE on its *own* internal validation. Deep-learning models run only when there "
        "is enough history (500 daily or 104 weekly points).",
        "- **v0.2** is the current code: 15 models plus a top-3 ensemble, all ranked on one common backtest by MASE.",
        "- **Same test for both.** Every series from the full-dataset benchmark (DMart, Walmart, Avocado and the Kaggle "
        "datasets Rossmann, Favorita and Store Item), the same held-out window (last 30 days or 13 weeks), and the same "
        "scoring code. Each version uses its own data preparation, models and model selection.",
        "- **Where it ran.** v0.1 ran on GitHub Actions (`.github/workflows/benchmark-v01.yml` and "
        "`benchmark-v01-dmart.yml`), each series in a fresh process. v0.2's results are those in "
        "[`../full_datasets/`](../full_datasets/results.md).",
        "",
        "## Headline",
        "",
        f"- **{o['n']} series** compared.",
        f"- v0.2 was more accurate on **{o['v02_wins']} of {o['n']}** series "
        f"({100 * o['v02_wins'] / o['n']:.0f}%); v0.1 on {o['v01_wins']}"
        + (f", tied on {o['ties']}" if o["ties"] else "") + f". Wilcoxon signed-rank p {pfmt(o['wilcoxon_p'])}.",
        f"- Median held-out MASE: **v0.2 {fmt(o['v02'])}** vs v0.1 {fmt(o['v01'])} (seasonal naive {fmt(o['naive'])}). "
        f"Geometric mean: v0.2 {fmt(o['v02_geomean'])} vs v0.1 {fmt(o['v01_geomean'])}, "
        f"{'an improvement' if impr > 0 else 'a change'} of {abs(impr):.0f}%.",
        f"- Beats seasonal naive: v0.2 on {o['v02_beats_naive']} of {o['n']}, v0.1 on {o['v01_beats_naive']} of {o['n']}.",
        f"- v0.1 trained its deep-learning models on {dl_trained} of {o['n']} series and selected one on {dl_sel}.",
        "",
        "![v0.1 vs v0.2 by dataset](images/fig1_v01_vs_v02_by_dataset.png)",
        "",
        "## By dataset",
        "",
        "| Dataset | Series | Median MASE v0.1 | Median MASE v0.2 | Seasonal naive | v0.2 better on | v0.1 beats naive | v0.2 beats naive | Wilcoxon p |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for g, s in by_group.items():
        L.append(f"| {g} | {s['n']} | {fmt(s['v01'])} | {fmt(s['v02'])} | {fmt(s['naive'])} | {s['v02_wins']} of {s['n']} | "
                 f"{s['v01_beats_naive']} of {s['n']} | {s['v02_beats_naive']} of {s['n']} | {pfmt(s['wilcoxon_p'])} |")
    L += [
        "",
        "![v0.1 vs v0.2, per series](images/fig2_paired_series.png)",
        "",
        "## v0.1's models",
        "",
        "| Model | Median held-out MASE | Chosen by v0.1 on | Series trained |",
        "|---|---|---|---|",
    ]
    for m, s in sorted(model_stats.items(), key=lambda kv: kv[1]["median"]):
        L.append(f"| {label(m)}{' (deep learning)' if m in DL_MODELS else ''} | {fmt(s['median'])} | {s['selected']} | {s['series']} |")
    L += [
        "",
        "![v0.1 model leaderboard](images/fig3_v01_model_leaderboard.png)",
        "",
        "## Every series",
        "",
        "| Dataset | Series | v0.1 selected | v0.1 MASE | v0.2 selected | v0.2 MASE | Seasonal naive |",
        "|---|---|---|---|---|---|---|",
    ]
    for g, ks in groups.items():
        for k in ks:
            a, b = v1[k], v2[k]
            L.append(f"| {g} | {series_name(b)} | {label(a['selected_model'])} | {fmt(a['selected_heldout_mase'])} | "
                     f"{label(b['selected_model'])} | {fmt(b['selected_heldout_mase'])} | {fmt(b['seasonal_naive_heldout_mase'])} |")
    if v1_failed or missing:
        L += ["", "## Not compared", ""]
        L += [f"- `{k}`: v0.1 failed: {v1[k].get('error')}" for k in v1_failed]
        if missing:
            L.append(f"- {len(missing)} series have v0.2 results but no v0.1 run.")
    L += [
        "",
        "## Caveats",
        "",
        "- One held-out window per series. The paired test treats series as independent, but stores, regions and "
        "totals from the same dataset overlap.",
        "- v0.1 ran on 4-core Linux machines and v0.2 mostly on a Mac (Kaggle series on the same kind of Linux "
        "machines). Accuracy does not depend on the machine, apart from tiny numerical differences; run times do, so "
        "they are not compared.",
        "- The DMart series were run on DMart totalled per day and category (`research/data/`), which gives exactly "
        "the same series as the raw POS file under both versions.",
        f"- {zero_both} Favorita store × family series sell nothing in the test window (books, baby care and similar); "
        "both versions score MASE 0 there, and they count as ties.",
    ]
    (DIR / "results.md").write_text("\n".join(L) + "\n")
    print(f"{len(both)} series compared, {len(v1_failed)} v0.1 failures, {len(missing)} without a v0.1 run")


if __name__ == "__main__":
    main()
