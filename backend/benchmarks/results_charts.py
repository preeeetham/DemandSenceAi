"""Draw the charts for research/results/model_performance/results_summary.md.

Inputs:
  - research/results/model_performance/app_runs.json (section 1: app runs)
  - figures copied from the README Results section and research/tables/*.tex
    (sections 2 and 3); each constant below names its source table.

Run from backend/ with the virtualenv:

    ./venv/bin/python benchmarks/results_charts.py

Writes PNGs (200 dpi, white background) to
research/results/model_performance/images/.
"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "research" / "results" / "model_performance"
OUT = RESULTS / "images"

# Validated categorical slots (dataviz reference palette, light mode):
# blue, orange, aqua pass all-pairs CVD checks. Below 3:1 contrast for
# orange/aqua, so every chart prints its values next to the marks.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GRAY = "#9c9c9c"
INK, INK_2, GRID = "#191919", "#666666", "#e5e5e5"

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "axes.titlecolor": INK,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": INK_2, "ytick.color": INK, "xtick.labelsize": 9, "ytick.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})

MODEL_LABEL = {
    "Ensemble": "Ensemble (top 3)", "ExponentialSmoothing": "Exp. smoothing", "HoltWinters": "Holt-Winters",
    "CrostonSBA": "Croston (SBA)", "RandomForest": "Random forest", "MovingAverage": "Moving average",
    "SeasonalNaive": "Seasonal naive", "AutoETS": "AutoETS",
}

RUN_LABEL = {
    "z": "DMart · quantity",
    "x": "DMart · quantity, price driver",
    "db5516ae": "DMart · revenue",
    "8cf4aee5": "Walmart · weekly sales",
    "10db6050": "Avocado · volume, all US",
    "8bb238fa": "Avocado · volume, Northeast",
    "y": "Avocado · volume, TotalUS, price driver",
    "e793fa3d": "Avocado · average price",
    "8672f6c9": "Retail sample · units, price + promo",
    "681689f6": "Retail sample · Detergent 2kg",
    "acee0ede": "Retail sample · 2023 quantity (run 1)",
    "d2c42d48": "Retail sample · 2023 quantity (run 2)",
}


def _note(fig, text):
    fig.text(0.01, 0.01, text, color=INK_2, fontsize=8, ha="left", va="bottom")


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("wrote", (OUT / name).relative_to(REPO))


def _baseline(ax, x=1.0, label="Seasonal-naive baseline (MASE 1.0)"):
    ax.axvline(x, color=INK_2, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(x, 1.0, f" {label}", transform=ax.get_xaxis_transform(), color=INK_2, fontsize=8, va="bottom")


# ── 1. Best model per app run ────────────────────────────────────────────────
def chart_app_best(runs):
    runs = sorted(runs, key=lambda r: r["best_mase"])
    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    y = range(len(runs))
    beats = [r["best_mase"] < 1 for r in runs]
    ax.barh(y, [r["best_mase"] for r in runs], height=0.62,
            color=[BLUE if b else GRAY for b in beats], zorder=2)
    for i, r in enumerate(runs):
        ax.text(r["best_mase"] + 0.015, i, f"{r['best_mase']:.3f}  {MODEL_LABEL.get(r['best_model'], r['best_model'])}",
                va="center", fontsize=8.5, color=INK)
    ax.set_yticks(list(y), [RUN_LABEL.get(r["saved_session"], r["saved_session"]) for r in runs])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.45)
    ax.set_xlabel("MASE of the selected model (lower is better)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    _baseline(ax)
    ax.set_title(f"Selected model per dataset run: {sum(beats)} of {len(runs)} beat the baseline", pad=18)
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=GRAY)]
    ax.legend(handles, ["Beats baseline", "Does not beat baseline"], loc="upper right", frameon=False, fontsize=8.5)
    _note(fig, "Source: forecasts saved by the app, 2026-11-21 to 2026-12-05 (app_runs.json). "
               "Scored on the app's backtest: 2 windows of 30 days (daily) or 12–13 weeks (weekly).")
    fig.subplots_adjust(bottom=0.14)
    _save(fig, "fig1_app_selected_model_mase.png")


# ── 2. Every model on every dataset (heatmap) ───────────────────────────────
def chart_app_heatmap(runs):
    keep = ["z", "db5516ae", "8cf4aee5", "10db6050", "8bb238fa", "e793fa3d", "8672f6c9", "681689f6"]
    by_id = {r["saved_session"]: r for r in runs}
    cols = [by_id[k] for k in keep if k in by_id]
    models = sorted({m["model"] for r in cols for m in r["ranking"]})
    grid = {(m["model"], i): m["mase"] for i, r in enumerate(cols) for m in r["ranking"]}

    def median(model):
        vals = sorted(grid[(model, i)] for i in range(len(cols)) if (model, i) in grid)
        return vals[len(vals) // 2]

    models.sort(key=median)
    data = [[grid.get((m, i), float("nan")) for i in range(len(cols))] for m in models]

    cmap = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f29a9a", "#b3282a"])
    norm = TwoSlopeNorm(vmin=0.4, vcenter=1.0, vmax=2.0)
    fig, ax = plt.subplots(figsize=(10.6, 7.4))
    clipped = [[min(max(v, 0.4), 2.0) for v in row] for row in data]
    im = ax.imshow(clipped, cmap=cmap, norm=norm, aspect="auto")
    for yi, row in enumerate(data):
        for xi, v in enumerate(row):
            dark = v < 0.6 or v > 1.7
            ax.text(xi, yi, f"{v:.2f}" if v < 10 else f"{v:.1f}", ha="center", va="center", fontsize=8,
                    color="white" if dark else INK)
    # Outline each column's winner.
    for xi in range(len(cols)):
        yi = min(range(len(models)), key=lambda m: data[m][xi])
        ax.add_patch(plt.Rectangle((xi - 0.5, yi - 0.5), 1, 1, fill=False, ec=INK, lw=1.6))
    ax.set_xticks(range(len(cols)), [textwrap.fill(RUN_LABEL[c["saved_session"]].replace(" · ", ": "), 15) for c in cols], fontsize=8.3)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(models)), [MODEL_LABEL.get(m, m) for m in models])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, ticks=[0.4, 0.7, 1.0, 1.5, 2.0])
    cb.set_label("MASE (blue beats baseline, red worse; colour capped at 2.0)", color=INK_2, fontsize=8.5)
    cb.outline.set_visible(False)
    ax.set_title("Every model on every dataset: no single model wins everywhere", pad=12, y=1.08)
    _note(fig, "Rows ordered by median MASE across these runs. Boxed cell = lowest MASE in the column. "
               "Source: app_runs.json.")
    _save(fig, "fig2_app_all_models_heatmap.png")


# ── 3. Model-selection study (README, Results: v0.2) ────────────────────────
SELECTION = [  # geo-mean MASE on held-out points, 10 series
    ("Common backtest + ensemble (current)", 0.765, BLUE),
    ("Old rule: lowest internal-CV RMSE", 0.862, GRAY),
    ("Seasonal naive", 1.169, GRAY),
]


def chart_selection():
    fig, ax = plt.subplots(figsize=(7.4, 2.7))
    for i, (label, v, c) in enumerate(SELECTION):
        ax.barh(i, v, height=0.58, color=c, zorder=2)
        ax.text(v + 0.012, i, f"{v:.3f}", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(SELECTION)), [s[0] for s in SELECTION])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.3)
    ax.set_xlabel("Geo-mean MASE on held-out data (lower is better)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Model selection: current method is 11% better than the old rule", pad=10)
    _note(fig, "10 series (5 real uploads, 5 synthetic); last 28 points (13 for short series) held out. Source: README, Results.")
    fig.subplots_adjust(bottom=0.3)
    _save(fig, "fig3_selection_study.png")


# ── 4. M5 study: median MASE by selection policy and level ──────────────────
# research/tables/cross_level.tex (median held-out MASE)
POLICIES = [
    ("Oracle (unachievable floor)", 0.785, 0.540, 0.571),
    ("Cross-validated MAE only", 0.892, 0.661, 0.676),
    ("Cross-validated RMSE only", 0.909, 0.693, 0.695),
    ("Always ARIMA", 1.068, 0.681, 0.692),
    ("Always Prophet", 0.949, 0.743, 0.695),
    ("Seasonal naive", 1.051, 0.752, 0.766),
    ("Composite score (v0.1)", 1.183, 0.773, 0.774),
    ("Naive (last value)", 1.598, 0.954, 0.876),
]
LEVELS = [("Level 9 · store × dept (n=70)", BLUE, "o"), ("Level 10 · item (n=200)", ORANGE, "s"),
          ("Level 12 · item × store (n=200)", AQUA, "D")]


def chart_m5_policies():
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    for i, row in enumerate(POLICIES):
        vals = row[1:]
        ax.plot([min(vals), max(vals)], [i, i], color=GRID, lw=2, zorder=1)
        for (name, color, marker), v in zip(LEVELS, vals):
            ax.scatter(v, i, s=46, color=color, marker=marker, edgecolor="white", linewidth=1.2, zorder=3)
        ax.text(max(vals) + 0.03, i, "  ".join(f"{v:.3f}" for v in vals), va="center", fontsize=7.8, color=INK_2)
    ax.set_yticks(range(len(POLICIES)), [p[0] for p in POLICIES])
    ax.get_yticklabels()[6].set_fontweight("bold")
    ax.invert_yaxis()
    ax.set_xlim(0.45, 2.05)
    ax.set_xlabel("Median MASE on held-out data (lower is better); values listed L9  L10  L12")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    _baseline(ax, label="MASE 1.0")
    ax.legend([plt.Line2D([], [], ls="", marker=m, color=c, markersize=7) for _, c, m in LEVELS],
              [n for n, _, _ in LEVELS], loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("M5 study: the old composite score loses to single-metric selection", pad=18)
    _note(fig, "487 M5 series; levels 3 and 5 (n=10, n=7) omitted as underpowered. Source: research/tables/cross_level.tex.")
    fig.subplots_adjust(bottom=0.17)
    _save(fig, "fig4_m5_policies_by_level.png")


# ── 5. M5 study: accuracy vs training cost (level 12) ───────────────────────
# research/tables/frontier.tex: (budget label, mean MASE, mean cost of selected model, s)
FRONTIER = [("0.01 s", 0.748, 0.0002), ("0.1 s", 0.745, 0.004), ("0.5 s", 0.745, 0.277),
            ("1 s", 0.716, 0.519), ("2 s", 0.698, 0.925), ("5 s", 0.717, 1.980),
            ("10 s", 0.733, 3.383), ("30 s", 0.736, 7.358), ("No budget", 0.735, 10.843)]
COMPOSITE_L12 = (0.769, 4.00)  # research/sections/results.tex, "Cost as a constraint"


def chart_m5_frontier():
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    xs = [c for _, _, c in FRONTIER]
    ys = [m for _, m, _ in FRONTIER]
    ax.plot(xs, ys, color=BLUE, lw=2, zorder=2)
    ax.scatter(xs, ys, s=40, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
    # Hand-placed labels so none collide with the line or each other.
    offsets = {"0.01 s": (0, 9, "center"), "0.5 s": (0, 9, "center"), "1 s": (-8, -3, "right"),
               "5 s": (8, -4, "left"), "10 s": (-6, 8, "right"), "No budget": (0, -15, "center")}
    for label, m, c in FRONTIER:
        if label not in offsets:
            continue
        dx, dy, ha = offsets[label]
        ax.annotate(label if label == "No budget" else f"{label} budget", (c, m), xytext=(dx, dy),
                    textcoords="offset points", ha=ha, fontsize=8, color=INK_2)
    ax.annotate("Best: 2 s budget\nMASE 0.698 at 0.93 s", (0.925, 0.698), xytext=(-125, -8),
                textcoords="offset points", fontsize=8.5, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=INK_2, lw=0.8))
    ax.scatter(*COMPOSITE_L12[::-1], s=60, marker="D", color=ORANGE, edgecolor="white", linewidth=1.5, zorder=4)
    ax.annotate("Old composite score\nMASE 0.769 at 4.00 s", COMPOSITE_L12[::-1], xytext=(-10, 0),
                textcoords="offset points", fontsize=8.5, color=INK, ha="right", va="center")
    ax.set_xscale("log")
    ax.set_xlim(0.0001, 40)
    ax.set_ylim(0.68, 0.785)
    ax.set_xlabel("Mean training time of the selected model, seconds (log scale)")
    ax.set_ylabel("Mean MASE on held-out data")
    ax.grid(color=GRID, lw=0.8, zorder=0)
    ax.legend([plt.Line2D([], [], color=BLUE, marker="o", lw=2),
               plt.Line2D([], [], ls="", marker="D", color=ORANGE, markersize=7)],
              ["Most accurate model within a training-time budget", "Old composite score"],
              loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("M5 level 12: a 2-second budget is 9% more accurate and 77% cheaper", pad=10)
    _note(fig, "Level 12 (item × store), n=200. Source: research/tables/frontier.tex and research/sections/results.tex.")
    fig.subplots_adjust(bottom=0.2)
    _save(fig, "fig5_m5_cost_vs_accuracy.png")


# ── 6. M5 study: what actually drove the composite score ────────────────────
# research/tables/term_dominance.tex: (term, nominal weight, effective share L9, L10, L12)
TERMS = [("Speed", 0.10, 0.883, 0.751, 0.631), ("R²", 0.10, 0.035, 0.101, 0.251),
         ("RMSE", 0.40, 0.035, 0.071, 0.054), ("MAE", 0.20, 0.019, 0.039, 0.028),
         ("MAPE", 0.20, 0.015, 0.029, 0.027), ("Stability", 0.10, 0.012, 0.010, 0.009)]


def chart_m5_terms():
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    for i, (term, nominal, *eff) in enumerate(TERMS):
        ax.plot([min(eff + [nominal]), max(eff + [nominal])], [i, i], color=GRID, lw=2, zorder=1)
        ax.scatter(nominal, i, s=70, facecolor="white", edgecolor=INK_2, linewidth=1.6, zorder=3)
        for (name, color, marker), v in zip(LEVELS, eff):
            ax.scatter(v, i, s=46, color=color, marker=marker, edgecolor="white", linewidth=1.2, zorder=4)
    ax.set_yticks(range(len(TERMS)), [t[0] for t in TERMS])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of the score (nominal weight vs measured influence on which model is picked)")
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0)
    ax.text(0.883, 0, "  88%", va="center", ha="left", fontsize=8.5, color=INK)
    ax.text(0.40, 2, "   40% nominal", va="center", ha="left", fontsize=8.5, color=INK_2)
    ax.legend([plt.Line2D([], [], ls="", marker="o", markerfacecolor="white", markeredgecolor=INK_2, markersize=8)]
              + [plt.Line2D([], [], ls="", marker=m, color=c, markersize=7) for _, c, m in LEVELS],
              ["Nominal weight"] + [f"Measured, {n.split(' (')[0]}" for n, _, _ in LEVELS],
              loc="lower right", frameon=False, fontsize=8.2)
    ax.set_title("M5 study: speed, meant to be 10% of the score, drove 63–88% of it", pad=10)
    _note(fig, "R² enters with weight −0.10 (shown as 10%). Source: research/tables/term_dominance.tex.")
    fig.subplots_adjust(bottom=0.2)
    _save(fig, "fig6_m5_score_term_influence.png")


def main():
    runs = json.loads((RESULTS / "app_runs.json").read_text())["runs"]
    chart_app_best(runs)
    chart_app_heatmap(runs)
    chart_selection()
    chart_m5_policies()
    chart_m5_frontier()
    chart_m5_terms()


if __name__ == "__main__":
    main()
