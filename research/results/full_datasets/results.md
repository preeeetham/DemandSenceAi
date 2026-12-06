# DemandSense on six full retail datasets

Generated 2026-12-06T06:22:26Z by `backend/benchmarks/full_dataset_report.py` from `series_results.jsonl` and `kaggle_*.jsonl` (written by `full_dataset_benchmark.py`). Do not edit by hand.

## What was run

- **Every row of every file.** DMart: 1,000,000 POS transactions. Walmart: 6,435 rows (45 stores × 143 weeks). Avocado: 18,249 rows (54 regions × 2 types × 169 weeks).
- **Three large Kaggle retail datasets, every row loaded.** [Rossmann Store Sales](https://www.kaggle.com/competitions/rossmann-store-sales): 1,017,209 rows, 1,115 German drugstores × 942 days (2013-01-01 to 2015-07-31). [Store Sales – Favorita](https://www.kaggle.com/competitions/store-sales-time-series-forecasting): 3,000,888 rows, 54 Ecuadorian stores × 33 product families × 1,684 days (2013–2017). [Store Item Demand](https://www.kaggle.com/competitions/demand-forecasting-kernels-only): 913,000 rows, 10 stores × 50 items × 1,826 days (2013–2017).
- **Kaggle series.** For each dataset: the whole-file total, every store total (Favorita 54, Store Item 10), and 200 series drawn at random with a fixed seed (42) from the finest level: Favorita store × family, Store Item store × item. Rossmann has no items, so its 200 random series are 200 of the 1,115 stores. Rossmann's closed days are kept as zero sales, as they are in the file.
- **Every series of the first three.** DMart: the whole-store total and each of the 5 product categories, for quantity and for revenue. Walmart: the all-store total and each of the 45 stores. Avocado: total volume for each of the 54 regions (including TotalUS), and the TotalUS average price.
- **The app's own pipeline.** Each series goes through `preprocess()`, then all 15 models plus the ensemble are trained and ranked on the app's backtest, and `select_best()` picks one, as `POST /forecast` does.
- **A real test.** The last 30 days (daily data) or 13 weeks (weekly data) were held back before training and used only for scoring. MASE below 1 means better than the in-sample seasonal-naive error; the seasonal-naive *model* is also scored on the same held-out window as a baseline.
- **DMart dates.** DMart has minute timestamps. The committed preprocessing would model it minute by minute, and the models would see only the last 2,000 minutes (about 33 hours). The benchmark totals DMart per calendar day instead (740 days), which is what the pending `resolve_frequency()` fix does.

## Headline

- **114 series** forecast and scored on held-out data.
- The selected model beat the seasonal-naive forecast on **66 of 114** series (58%).
- Median held-out MASE: **0.788** for the selected model, against 1.009 for seasonal naive and 0.640 for the best model in hindsight (unachievable floor).
- DemandSense picked the model that turned out best on the test window in 15 of 114 series.
- Median time per series (all 16 models, backtest included): 4 s.

| Source | Series | Median MASE, selected | Median, seasonal naive | Median, best in hindsight | Beats seasonal naive |
|---|---|---|---|---|---|
| DMart, Walmart, Avocado | 113 | 0.792 | 1.016 | 0.642 | 65 of 113 (58%) |
| Kaggle: Rossmann, Favorita, Store Item | 1 | 0.483 | 0.771 | 0.322 | 1 of 1 (100%) |

![Held-out MASE of every series, by dataset](images/fig1_heldout_mase_by_dataset.png)

## Results by dataset

| Dataset | Series | Median MASE, selected | Geo-mean, selected | Median, seasonal naive | Median, best in hindsight | Beats seasonal naive | MASE < 1 | Median backtest MASE, selected |
|---|---|---|---|---|---|---|---|---|
| DMart · quantity | 6 | 0.729 | 0.766 | 1.130 | 0.716 | 6 of 6 | 6 of 6 | 0.718 |
| DMart · revenue | 6 | 0.766 | 0.795 | 1.216 | 0.748 | 6 of 6 | 6 of 6 | 0.766 |
| Walmart · weekly sales | 46 | 0.527 | 0.498 | 0.725 | 0.428 | 40 of 46 | 45 of 46 | 0.681 |
| Avocado · volume | 54 | 1.448 | 1.381 | 1.178 | 0.765 | 12 of 54 | 19 of 54 | 0.677 |
| Avocado · average price | 1 | 0.494 | 0.494 | 0.727 | 0.350 | 1 of 1 | 1 of 1 | 0.903 |
| Rossmann · total + stores | 1 | 0.483 | 0.483 | 0.771 | 0.322 | 1 of 1 | 1 of 1 | 0.611 |

The last column is the score the app shows (its backtest inside the training data). Comparing it with the held-out median shows how much the in-app score flatters the real accuracy.

![Selected model vs seasonal naive, per series](images/fig2_selected_vs_seasonal_naive.png)

## Models across all series

| Model | Median held-out MASE | Best in hindsight on | Selected on | Series trained |
|---|---|---|---|---|
| Theta | 0.739 | 32 | 10 | 114 |
| SARIMAX | 0.799 | 1 | 0 | 114 |
| SARIMA | 0.799 | 6 | 1 | 114 |
| Ensemble (top 3) | 0.802 | 13 | 50 | 114 |
| Holt-Winters | 0.829 | 12 | 3 | 114 |
| AutoETS | 0.852 | 5 | 6 | 114 |
| MSTL | 0.858 | 11 | 2 | 114 |
| Prophet | 0.885 | 10 | 10 | 114 |
| Random forest | 0.997 | 4 | 2 | 114 |
| Seasonal naive | 1.009 | 1 | 7 | 114 |
| XGBoost | 1.021 | 2 | 2 | 114 |
| SVM | 1.039 | 3 | 2 | 114 |
| Exp. smoothing | 1.226 | 1 | 0 | 114 |
| Croston (SBA) | 1.267 | 3 | 7 | 114 |
| ARIMA | 1.272 | 6 | 10 | 114 |
| Moving average | 1.296 | 4 | 2 | 114 |

![Model leaderboard](images/fig3_model_leaderboard.png)

## Every series

| Dataset | Series | Rows | Periods | Test window | Selected | Held-out MASE | Seasonal naive | Best in hindsight | Backtest MASE | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| DMart · quantity | All rows (total) | 1,000,000 | 740 | 2024-12-11 – 2025-01-09 | XGBoost | 0.910 | 1.259 | SARIMAX (0.854) | 0.716 | 16 |
| DMart · quantity | ProductCategory Beauty & Personal Care | 199,892 | 740 | 2024-12-11 – 2025-01-09 | Holt-Winters | 0.670 | 0.917 | Random forest (0.619) | 0.607 | 14 |
| DMart · quantity | ProductCategory Clothing | 199,927 | 740 | 2024-12-11 – 2025-01-09 | Prophet | 0.704 | 1.271 | SVM (0.686) | 0.838 | 14 |
| DMart · quantity | ProductCategory Electronics | 200,113 | 740 | 2024-12-11 – 2025-01-09 | Theta | 0.665 | 0.855 | MSTL (0.644) | 0.640 | 14 |
| DMart · quantity | ProductCategory Grocery | 199,644 | 740 | 2024-12-11 – 2025-01-09 | Theta | 0.939 | 1.424 | Moving average (0.915) | 0.762 | 16 |
| DMart · quantity | ProductCategory Home & Kitchen | 200,424 | 740 | 2024-12-11 – 2025-01-09 | XGBoost | 0.753 | 1.001 | AutoETS (0.746) | 0.721 | 15 |
| DMart · revenue | All rows (total) | 1,000,000 | 740 | 2024-12-11 – 2025-01-09 | Holt-Winters | 0.872 | 1.239 | Random forest (0.784) | 0.788 | 12 |
| DMart · revenue | ProductCategory Beauty & Personal Care | 199,892 | 740 | 2024-12-11 – 2025-01-09 | AutoETS | 0.723 | 1.134 | Random forest (0.670) | 0.676 | 9 |
| DMart · revenue | ProductCategory Clothing | 199,927 | 740 | 2024-12-11 – 2025-01-09 | Ensemble (top 3) | 0.747 | 1.308 | Theta (0.738) | 0.904 | 11 |
| DMart · revenue | ProductCategory Electronics | 200,113 | 740 | 2024-12-11 – 2025-01-09 | Theta | 0.682 | 0.990 | Croston (SBA) (0.600) | 0.595 | 13 |
| DMart · revenue | ProductCategory Grocery | 199,644 | 740 | 2024-12-11 – 2025-01-09 | AutoETS | 1.000 | 1.517 | Croston (SBA) (0.861) | 0.784 | 10 |
| DMart · revenue | ProductCategory Home & Kitchen | 200,424 | 740 | 2024-12-11 – 2025-01-09 | ARIMA | 0.785 | 1.193 | Random forest (0.759) | 0.748 | 12 |
| Walmart · weekly sales | All rows (total) | 6,435 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.424 | 0.621 | Theta (0.419) | 0.901 | 3 |
| Walmart · weekly sales | Store 1 | 143 | 143 | 2012-08-03 – 2012-10-26 | AutoETS | 0.534 | 0.722 | AutoETS (0.534) | 0.876 | 3 |
| Walmart · weekly sales | Store 2 | 143 | 143 | 2012-08-03 – 2012-10-26 | AutoETS | 0.574 | 1.220 | Theta (0.528) | 0.732 | 3 |
| Walmart · weekly sales | Store 3 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.500 | 1.055 | Moving average (0.342) | 1.071 | 2 |
| Walmart · weekly sales | Store 4 | 143 | 143 | 2012-08-03 – 2012-10-26 | Theta | 0.309 | 0.373 | ARIMA (0.293) | 0.350 | 3 |
| Walmart · weekly sales | Store 5 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.530 | 0.930 | AutoETS (0.475) | 0.710 | 2 |
| Walmart · weekly sales | Store 6 | 143 | 143 | 2012-08-03 – 2012-10-26 | Theta | 0.595 | 0.857 | MSTL (0.437) | 0.834 | 2 |
| Walmart · weekly sales | Store 7 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.825 | 0.310 | Seasonal naive (0.310) | 0.339 | 3 |
| Walmart · weekly sales | Store 8 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.822 | 1.228 | Theta (0.810) | 0.831 | 3 |
| Walmart · weekly sales | Store 9 | 143 | 143 | 2012-08-03 – 2012-10-26 | Theta | 0.543 | 0.641 | Prophet (0.438) | 0.617 | 2 |
| Walmart · weekly sales | Store 10 | 143 | 143 | 2012-08-03 – 2012-10-26 | Prophet | 0.511 | 0.543 | Ensemble (top 3) (0.425) | 0.787 | 3 |
| Walmart · weekly sales | Store 11 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.662 | 0.907 | Ensemble (top 3) (0.662) | 0.829 | 3 |
| Walmart · weekly sales | Store 12 | 143 | 143 | 2012-08-03 – 2012-10-26 | AutoETS | 0.501 | 0.537 | Ensemble (top 3) (0.400) | 0.871 | 2 |
| Walmart · weekly sales | Store 13 | 143 | 143 | 2012-08-03 – 2012-10-26 | Theta | 0.541 | 0.744 | Ensemble (top 3) (0.282) | 0.716 | 3 |
| Walmart · weekly sales | Store 14 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.312 | 2.022 | AutoETS (0.294) | 0.823 | 3 |
| Walmart · weekly sales | Store 15 | 143 | 143 | 2012-08-03 – 2012-10-26 | Prophet | 0.402 | 0.517 | Theta (0.348) | 0.668 | 3 |
| Walmart · weekly sales | Store 16 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.524 | 0.702 | Ensemble (top 3) (0.524) | 1.005 | 3 |
| Walmart · weekly sales | Store 17 | 143 | 143 | 2012-08-03 – 2012-10-26 | Theta | 0.478 | 0.830 | AutoETS (0.422) | 0.492 | 3 |
| Walmart · weekly sales | Store 18 | 143 | 143 | 2012-08-03 – 2012-10-26 | Theta | 0.836 | 1.274 | ARIMA (0.555) | 0.396 | 2 |
| Walmart · weekly sales | Store 19 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.567 | 0.630 | Prophet (0.515) | 0.873 | 3 |
| Walmart · weekly sales | Store 20 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.524 | 0.834 | Theta (0.492) | 1.168 | 3 |
| Walmart · weekly sales | Store 21 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.523 | 1.036 | Ensemble (top 3) (0.523) | 0.501 | 2 |
| Walmart · weekly sales | Store 22 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.529 | 0.704 | Theta (0.513) | 0.711 | 3 |
| Walmart · weekly sales | Store 23 | 143 | 143 | 2012-08-03 – 2012-10-26 | Prophet | 0.545 | 0.597 | Prophet (0.545) | 0.580 | 3 |
| Walmart · weekly sales | Store 24 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.560 | 0.697 | Theta (0.537) | 0.693 | 3 |
| Walmart · weekly sales | Store 25 | 143 | 143 | 2012-08-03 – 2012-10-26 | Prophet | 0.419 | 0.816 | Prophet (0.419) | 0.704 | 3 |
| Walmart · weekly sales | Store 26 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.540 | 0.635 | SARIMA (0.539) | 0.792 | 3 |
| Walmart · weekly sales | Store 27 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.333 | 0.728 | Ensemble (top 3) (0.333) | 0.445 | 2 |
| Walmart · weekly sales | Store 28 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 1.021 | 1.024 | Theta (0.943) | 1.253 | 3 |
| Walmart · weekly sales | Store 29 | 143 | 143 | 2012-08-03 – 2012-10-26 | Prophet | 0.979 | 0.923 | Theta (0.862) | 0.513 | 3 |
| Walmart · weekly sales | Store 30 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.376 | 1.409 | Exp. smoothing (0.320) | 0.409 | 3 |
| Walmart · weekly sales | Store 31 | 143 | 143 | 2012-08-03 – 2012-10-26 | Seasonal naive | 0.558 | 0.558 | XGBoost (0.392) | 0.425 | 3 |
| Walmart · weekly sales | Store 32 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.613 | 0.767 | MSTL (0.502) | 0.649 | 4 |
| Walmart · weekly sales | Store 33 | 143 | 143 | 2012-08-03 – 2012-10-26 | ARIMA | 0.284 | 0.680 | ARIMA (0.284) | 0.372 | 3 |
| Walmart · weekly sales | Store 34 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.381 | 0.910 | Ensemble (top 3) (0.381) | 0.833 | 3 |
| Walmart · weekly sales | Store 35 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.598 | 0.394 | MSTL (0.128) | 0.140 | 2 |
| Walmart · weekly sales | Store 36 | 143 | 143 | 2012-08-03 – 2012-10-26 | ARIMA | 0.099 | 0.721 | ARIMA (0.099) | 0.132 | 2 |
| Walmart · weekly sales | Store 37 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.707 | 0.763 | Theta (0.536) | 0.806 | 4 |
| Walmart · weekly sales | Store 38 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.501 | 0.697 | ARIMA (0.290) | 0.331 | 3 |
| Walmart · weekly sales | Store 39 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.335 | 1.039 | Prophet (0.239) | 0.376 | 4 |
| Walmart · weekly sales | Store 40 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.491 | 0.598 | Ensemble (top 3) (0.491) | 0.936 | 3 |
| Walmart · weekly sales | Store 41 | 143 | 143 | 2012-08-03 – 2012-10-26 | Prophet | 0.327 | 1.186 | Prophet (0.327) | 0.419 | 3 |
| Walmart · weekly sales | Store 42 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.901 | 0.553 | ARIMA (0.431) | 0.374 | 3 |
| Walmart · weekly sales | Store 43 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.242 | 0.494 | Ensemble (top 3) (0.242) | 0.349 | 2 |
| Walmart · weekly sales | Store 44 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.381 | 1.628 | Theta (0.316) | 0.405 | 2 |
| Walmart · weekly sales | Store 45 | 143 | 143 | 2012-08-03 – 2012-10-26 | Ensemble (top 3) | 0.824 | 0.637 | Croston (SBA) (0.526) | 0.603 | 3 |
| Avocado · volume | region Albany | 338 | 169 | 2017-12-31 – 2018-03-25 | Moving average | 1.355 | 0.754 | MSTL (0.642) | 0.572 | 5 |
| Avocado · volume | region Atlanta | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.955 | 1.130 | Holt-Winters (0.940) | 0.444 | 4 |
| Avocado · volume | region BaltimoreWashington | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 2.867 | 1.905 | Holt-Winters (0.962) | 0.370 | 4 |
| Avocado · volume | region Boise | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.836 | 0.825 | Prophet (0.713) | 0.615 | 4 |
| Avocado · volume | region Boston | 338 | 169 | 2017-12-31 – 2018-03-25 | Holt-Winters | 1.042 | 1.024 | MSTL (0.900) | 0.580 | 4 |
| Avocado · volume | region BuffaloRochester | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 1.573 | 0.729 | MSTL (0.381) | 0.666 | 5 |
| Avocado · volume | region California | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.279 | 0.903 | Holt-Winters (0.758) | 0.901 | 4 |
| Avocado · volume | region Charlotte | 338 | 169 | 2017-12-31 – 2018-03-25 | Moving average | 3.689 | 2.730 | SARIMA (1.292) | 0.541 | 5 |
| Avocado · volume | region Chicago | 338 | 169 | 2017-12-31 – 2018-03-25 | Prophet | 1.660 | 1.204 | Theta (0.766) | 0.619 | 4 |
| Avocado · volume | region CincinnatiDayton | 338 | 169 | 2017-12-31 – 2018-03-25 | Seasonal naive | 0.792 | 0.792 | XGBoost (0.489) | 0.988 | 5 |
| Avocado · volume | region Columbus | 338 | 169 | 2017-12-31 – 2018-03-25 | Seasonal naive | 0.994 | 0.994 | Theta (0.770) | 1.008 | 5 |
| Avocado · volume | region DallasFtWorth | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.906 | 1.493 | SVM (1.330) | 0.907 | 4 |
| Avocado · volume | region Denver | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.735 | 0.931 | SARIMA (0.729) | 0.677 | 5 |
| Avocado · volume | region Detroit | 338 | 169 | 2017-12-31 – 2018-03-25 | Seasonal naive | 1.105 | 1.105 | Holt-Winters (0.969) | 1.038 | 5 |
| Avocado · volume | region GrandRapids | 338 | 169 | 2017-12-31 – 2018-03-25 | Seasonal naive | 0.779 | 0.779 | MSTL (0.735) | 0.394 | 4 |
| Avocado · volume | region GreatLakes | 338 | 169 | 2017-12-31 – 2018-03-25 | SARIMA | 1.022 | 1.016 | Theta (0.701) | 0.767 | 4 |
| Avocado · volume | region HarrisburgScranton | 338 | 169 | 2017-12-31 – 2018-03-25 | AutoETS | 2.456 | 1.440 | Holt-Winters (0.743) | 0.419 | 5 |
| Avocado · volume | region HartfordSpringfield | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 2.089 | 1.281 | SARIMA (1.031) | 0.493 | 5 |
| Avocado · volume | region Houston | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 2.810 | 1.836 | Prophet (1.338) | 0.677 | 5 |
| Avocado · volume | region Indianapolis | 338 | 169 | 2017-12-31 – 2018-03-25 | MSTL | 0.931 | 1.488 | Theta (0.687) | 0.917 | 5 |
| Avocado · volume | region Jacksonville | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 1.467 | 0.876 | Theta (0.608) | 0.336 | 5 |
| Avocado · volume | region LasVegas | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.950 | 0.943 | Holt-Winters (0.638) | 1.027 | 5 |
| Avocado · volume | region LosAngeles | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.764 | 1.082 | Ensemble (top 3) (0.764) | 1.205 | 4 |
| Avocado · volume | region Louisville | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.977 | 1.171 | Theta (0.911) | 0.750 | 5 |
| Avocado · volume | region MiamiFtLauderdale | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.360 | 1.023 | Theta (0.768) | 0.482 | 5 |
| Avocado · volume | region Midsouth | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 4.304 | 1.958 | Theta (0.864) | 0.904 | 5 |
| Avocado · volume | region Nashville | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.009 | 0.861 | MSTL (0.653) | 0.745 | 5 |
| Avocado · volume | region NewOrleansMobile | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 1.548 | 1.271 | Holt-Winters (0.460) | 0.624 | 4 |
| Avocado · volume | region NewYork | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 2.151 | 1.528 | Theta (0.886) | 0.443 | 4 |
| Avocado · volume | region Northeast | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.993 | 1.352 | Theta (0.773) | 0.556 | 5 |
| Avocado · volume | region NorthernNewEngland | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.459 | 1.185 | MSTL (0.793) | 0.885 | 5 |
| Avocado · volume | region Orlando | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 1.780 | 1.207 | Theta (0.694) | 0.408 | 5 |
| Avocado · volume | region Philadelphia | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.932 | 1.255 | Holt-Winters (0.812) | 0.357 | 4 |
| Avocado · volume | region PhoenixTucson | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.868 | 0.968 | SARIMA (0.791) | 0.964 | 4 |
| Avocado · volume | region Pittsburgh | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 1.712 | 1.415 | SVM (0.912) | 0.255 | 5 |
| Avocado · volume | region Plains | 338 | 169 | 2017-12-31 – 2018-03-25 | Seasonal naive | 1.438 | 1.438 | Holt-Winters (0.799) | 0.733 | 4 |
| Avocado · volume | region Portland | 338 | 169 | 2017-12-31 – 2018-03-25 | Prophet | 0.682 | 1.126 | Ensemble (top 3) (0.576) | 1.031 | 4 |
| Avocado · volume | region RaleighGreensboro | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 3.586 | 2.587 | Theta (1.332) | 0.631 | 5 |
| Avocado · volume | region RichmondNorfolk | 338 | 169 | 2017-12-31 – 2018-03-25 | SVM | 1.843 | 1.782 | Theta (0.826) | 0.736 | 5 |
| Avocado · volume | region Roanoke | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 3.144 | 2.057 | Theta (0.854) | 1.080 | 5 |
| Avocado · volume | region Sacramento | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 1.536 | 1.486 | Theta (0.899) | 0.739 | 4 |
| Avocado · volume | region SanDiego | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.860 | 1.052 | Moving average (0.828) | 0.940 | 4 |
| Avocado · volume | region SanFrancisco | 338 | 169 | 2017-12-31 – 2018-03-25 | Croston (SBA) | 2.166 | 1.348 | Holt-Winters (0.845) | 0.504 | 4 |
| Avocado · volume | region Seattle | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.772 | 1.396 | Prophet (0.675) | 0.809 | 5 |
| Avocado · volume | region SouthCarolina | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 2.325 | 1.482 | Theta (0.752) | 0.543 | 5 |
| Avocado · volume | region SouthCentral | 338 | 169 | 2017-12-31 – 2018-03-25 | Random forest | 2.513 | 1.636 | Holt-Winters (1.597) | 1.010 | 5 |
| Avocado · volume | region Southeast | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 1.782 | 1.075 | Theta (0.723) | 0.372 | 5 |
| Avocado · volume | region Spokane | 338 | 169 | 2017-12-31 – 2018-03-25 | Theta | 0.669 | 1.245 | Prophet (0.578) | 0.734 | 5 |
| Avocado · volume | region StLouis | 338 | 169 | 2017-12-31 – 2018-03-25 | SVM | 0.933 | 1.316 | Theta (0.684) | 0.455 | 4 |
| Avocado · volume | region Syracuse | 338 | 169 | 2017-12-31 – 2018-03-25 | Random forest | 0.859 | 0.776 | MSTL (0.383) | 0.530 | 5 |
| Avocado · volume | region Tampa | 338 | 169 | 2017-12-31 – 2018-03-25 | ARIMA | 1.498 | 1.120 | Theta (0.763) | 0.475 | 5 |
| Avocado · volume | region TotalUS | 338 | 169 | 2017-12-31 – 2018-03-25 | Seasonal naive | 0.980 | 0.980 | Theta (0.573) | 1.042 | 5 |
| Avocado · volume | region West | 338 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.453 | 0.649 | Ensemble (top 3) (0.453) | 1.055 | 5 |
| Avocado · volume | region WestTexNewMexico | 335 | 169 | 2017-12-31 – 2018-03-25 | Ensemble (top 3) | 0.686 | 0.785 | Holt-Winters (0.517) | 0.860 | 5 |
| Avocado · average price | region TotalUS | 338 | 169 | 2017-12-31 – 2018-03-25 | MSTL | 0.494 | 0.727 | Moving average (0.350) | 0.903 | 7 |
| Rossmann · total + stores | All rows (total) | 1,017,209 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.483 | 0.771 | SARIMA (0.322) | 0.611 | 36 |

## Caveats

- One held-out window per series (the most recent 30 days or 13 weeks). A different window could rank models differently; the paper's M5 study uses many more series for statistical tests.
- Walmart's 45 stores and Avocado's 54 regions overlap in what they measure (Avocado regions include states, multi-state regions and TotalUS), so series are not independent.
- The Kaggle random series are a sample (seed 42): 200 of 1,115 Rossmann stores, 200 of 1,782 Favorita store × family series and 200 of 500 Store Item store × item series.
- Store Item Demand is widely believed to be synthetic (very regular trend and weekly pattern), so it tests the pipeline more than real-world messiness.
- DMart was totalled per day by the benchmark (see *What was run*); on the committed code the app does not do this yet.
