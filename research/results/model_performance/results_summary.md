# DemandSense: model performance results

Compiled 2026-12-05 from four sources (listed at the end). The per-run data behind section 1 is in [`app_runs.json`](app_runs.json).

Charts are in [`images/`](images/), drawn by `backend/benchmarks/results_charts.py` from the same figures.

**How to read the scores.** Each forecast trains 16 models: 15 forecasting models plus an ensemble that averages the top 3. They are ranked by **MASE** on a common backtest, in which each model forecasts recent windows it was not trained on (2 windows of 30 days for daily data; 12 to 13 weeks for weekly data). MASE below 1.0 means the model beat a simple "same as last season" forecast. Lower is better.

## 1. Real datasets run through the app

| Dataset | Forecast | History | Best model | MASE | Beats baseline? | Weakest model (MASE) |
|---|---|---|---|---|---|---|
| DMart POS (1M transactions, totalled per day) | Quantity sold | 740 days | SARIMAX | 0.783 | Yes | AutoETS (15.55) |
| DMart POS | Quantity, unit price as a driver | 740 days | ARIMA | 0.797 | Yes | AutoETS (15.55) |
| DMart POS | Revenue (`Total`) | 740 days | Ensemble | 0.781 | Yes | Seasonal naive (1.13) |
| Walmart | Weekly sales | 143 weeks (2010–2012) | Theta | 0.549 | Yes | Croston SBA (1.46) |
| Avocado | Total volume, all US | 169 weeks (2015–2018) | Ensemble | 0.827 | Yes | Croston SBA (2.06) |
| Avocado | Total volume, Northeast region | 169 weeks | Holt-Winters | 0.676 | Yes | Croston SBA (1.56) |
| Avocado | Total volume, TotalUS region, average price as a driver | 169 weeks | Seasonal naive | 1.064 | No | Croston SBA (2.13) |
| Avocado | Average price | 169 weeks | Ensemble | 1.029 | No | SARIMAX (6.30) |
| Retail sample file | Units sold, price and promo as drivers | 240 days | SARIMAX | 0.549 | Yes | Random Forest (1.35) |
| Retail sample file | One product (Detergent 2kg) | 731 days | Ensemble | 0.774 | Yes | XGBoost (1.45) |
| Retail sample file | Daily quantity, 2023 (two runs) | 366 days | ARIMA / Exp. smoothing | 0.542 / 0.559 | Yes | Seasonal naive (0.93 / 0.87) |

![Selected model's MASE for each dataset run](images/fig1_app_selected_model_mase.png)

![MASE of every model on eight of the runs](images/fig2_app_all_models_heatmap.png)

**Findings**

- All 16 models trained successfully in every run.
- The ensemble was the best or second-best model in 10 of the 12 runs.
- Sales volumes were forecast well (MASE 0.54–0.83). Avocado **prices**, and the TotalUS volume run with price as a driver, did not beat the baseline, so the app labels those forecasts as indicative.
- Ranking all models on the same backtest matters: some models fail badly on some series (AutoETS at 15.55 on DMart quantity, SARIMAX at 6.30 on avocado prices), and the ranking keeps them from being selected.
- The best model differs from dataset to dataset (SARIMAX, ARIMA, Theta, Holt-Winters, Ensemble), so no single fixed model would be a safe default.

## 2. Model-selection study (current version, v0.2)

10 series (5 real uploads, 5 synthetic). The last 28 points (13 for short series) were held out and never used for training or selection.

| How the model is chosen | Geo-mean MASE (lower is better) |
|---|---|
| Common backtest + ensemble (current) | **0.765** |
| Old rule: lowest internal cross-validation RMSE, same models | 0.862 |
| Seasonal naive baseline | 1.169 |

![Model-selection study: geo-mean MASE by selection method](images/fig3_selection_study.png)

- The current method is about 11% more accurate than the old rule and about 35% better than the baseline.
- A 731-row daily series now runs end to end in about 20 s, down from about 100 s, because models run in separate processes.

## 3. Research study on the M5 (Walmart) dataset (earlier version, v0.1)

487 series at five levels of the M5 hierarchy, about 1,941 daily observations each, with 19 models including 7 deep-learning models.

- The old six-term weighted score for choosing a model **lost** to simply picking the model with the lowest cross-validated error. It lost on 50 of 61 decided series at level 9 (p<sub>Holm</sub> = 2.1×10⁻⁷) and 117 of 169 at level 10 (p<sub>Holm</sub> = 3.6×10⁻⁶). At level 12 (item-store) the direction was the same but only marginal (p<sub>Holm</sub> = 0.079).
- **Why:** the speed term, nominally 10% of the weight, accounted for 63–88% of the score's discriminating power. RMSE, nominally 40%, accounted for 3.5–7.1%. The composite never selected SARIMA or SARIMAX at level 9, although RMSE-based selection picked them in 57 of 70 series.
![M5 study: median MASE by selection policy at levels 9, 10 and 12](images/fig4_m5_policies_by_level.png)

![M5 study: nominal weight vs measured influence of each score term](images/fig6_m5_score_term_influence.png)

- Fixing the normalisation made the weights behave as intended but did not improve accuracy (level 9: 1.324 → 1.311 MASE, p = 0.21).
- **Better rule:** the most accurate model that trains within about 1.5–2 seconds. Under nested cross-validation it beat single-metric ranking by about 0.040 MASE at levels 10 and 12, winning in all 5 folds.
- At matched cost (level 12, means): the 2-second budget reached 0.698 MASE using 0.93 s, against the composite's 0.769 using 4.00 s (**9% more accurate, 77% cheaper**) and unconstrained selection's 0.735 using 10.84 s.
![M5 level 12: accuracy vs training cost of budget-constrained selection, and the old composite score](images/fig5_m5_cost_vs_accuracy.png)

- Choosing a configuration on the same series it is scored on overstated accuracy by 0.119–0.204 MASE, 3 to 5 times larger than any real effect measured.
- Deep-learning models trained on every series but were almost never the most accurate.
- These findings led to the current design (section 2): a common backtest, ranking on accuracy only, and an ensemble of the top three.

## 4. Data quality

- All 10 clean dataset shapes in the generalisation check came out unchanged, with zero warnings.
- Faults found in testing that used to go unnoticed are now fixed and reported:
  - US thousands separators read as decimals (1000× errors)
  - day-first monthly dates collapsing into one month
  - typo dates inventing thousands of days
  - real seasonal peaks being capped
- Accuracy on clean data is unchanged (MASE 0.68).
- The warnings now reach the API response and the app. Tests: 3 of 3 passed; full fast suite 175 of 175 passed. See [`../data_preparation/`](../data_preparation/README.md).

## Sources and caveats

| Section | Source |
|---|---|
| 1 | Forecasts the app saved locally (`backend/session_data/forecast/`, not in git), runs from 2026-11-21 to 2026-12-05, extracted to [`app_runs.json`](app_runs.json) |
| 2 | Repository README, *Results*; `backend/benchmarks/selection_benchmark.py` |
| 3 | `research/sections/results.tex` (paper) and its tables |
| 4 | `DATA_HEALTH_DESIGN.md`, `backend/benchmarks/data_health/`, and `research/results/data_preparation/` |

- Section 1 figures are single runs scored on the app's own backtest, not on a separate held-out test like sections 2 and 3, so they show how well models did on recent history rather than a final accuracy claim.
- Some section 1 runs predate later preprocessing fixes.
- Dataset names in section 1 were inferred from column names and date ranges. "Retail sample file" covers uploads that are not DMart, Walmart or Avocado.
