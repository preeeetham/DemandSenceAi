# DemandSense on six full retail datasets

Generated 2026-12-06T07:53:26Z by `backend/benchmarks/full_dataset_report.py` from `series_results.jsonl` and `kaggle_*.jsonl` (written by `full_dataset_benchmark.py`). Do not edit by hand.

## What was run

- **Every row of every file.** DMart: 1,000,000 POS transactions. Walmart: 6,435 rows (45 stores × 143 weeks). Avocado: 18,249 rows (54 regions × 2 types × 169 weeks).
- **Three large Kaggle retail datasets, every row loaded.** [Rossmann Store Sales](https://www.kaggle.com/competitions/rossmann-store-sales): 1,017,209 rows, 1,115 German drugstores × 942 days (2013-01-01 to 2015-07-31). [Store Sales – Favorita](https://www.kaggle.com/competitions/store-sales-time-series-forecasting): 3,000,888 rows, 54 Ecuadorian stores × 33 product families × 1,684 days (2013–2017). [Store Item Demand](https://www.kaggle.com/competitions/demand-forecasting-kernels-only): 913,000 rows, 10 stores × 50 items × 1,826 days (2013–2017).
- **Kaggle series.** For each dataset: the whole-file total, every store total (Favorita 54, Store Item 10), and 200 series drawn at random with a fixed seed (42) from the finest level: Favorita store × family, Store Item store × item. Rossmann has no items, so its 200 random series are 200 of the 1,115 stores. Rossmann's closed days are kept as zero sales, as they are in the file.
- **Every series of the first three.** DMart: the whole-store total and each of the 5 product categories, for quantity and for revenue. Walmart: the all-store total and each of the 45 stores. Avocado: total volume for each of the 54 regions (including TotalUS), and the TotalUS average price.
- **The app's own pipeline.** Each series goes through `preprocess()`, then all 15 models plus the ensemble are trained and ranked on the app's backtest, and `select_best()` picks one, as `POST /forecast` does.
- **A real test.** The last 30 days (daily data) or 13 weeks (weekly data) were held back before training and used only for scoring. MASE below 1 means better than the in-sample seasonal-naive error; the seasonal-naive *model* is also scored on the same held-out window as a baseline.
- **DMart dates.** DMart has minute timestamps. The committed preprocessing would model it minute by minute, and the models would see only the last 2,000 minutes (about 33 hours). The benchmark totals DMart per calendar day instead (740 days), which is what the pending `resolve_frequency()` fix does.

## Headline

- **780 series** forecast and scored on held-out data.
- The selected model beat the seasonal-naive forecast on **622 of 780** series (80%).
- Median held-out MASE: **0.758** for the selected model, against 1.024 for seasonal naive and 0.657 for the best model in hindsight (unachievable floor).
- DemandSense picked the model that turned out best on the test window in 182 of 780 series.
- Median time per series (all 16 models, backtest included): 65 s.

| Source | Series | Median MASE, selected | Median, seasonal naive | Median, best in hindsight | Beats seasonal naive |
|---|---|---|---|---|---|
| DMart, Walmart, Avocado | 113 | 0.792 | 1.016 | 0.642 | 65 of 113 (58%) |
| Kaggle: Rossmann, Favorita, Store Item | 667 | 0.756 | 1.027 | 0.659 | 557 of 667 (84%) |

![Held-out MASE of every series, by dataset](images/fig1_heldout_mase_by_dataset.png)

## Results by dataset

| Dataset | Series | Median MASE, selected | Geo-mean, selected | Median, seasonal naive | Median, best in hindsight | Beats seasonal naive | MASE < 1 | Median backtest MASE, selected |
|---|---|---|---|---|---|---|---|---|
| DMart · quantity | 6 | 0.729 | 0.766 | 1.130 | 0.716 | 6 of 6 | 6 of 6 | 0.718 |
| DMart · revenue | 6 | 0.766 | 0.795 | 1.216 | 0.748 | 6 of 6 | 6 of 6 | 0.766 |
| Walmart · weekly sales | 46 | 0.527 | 0.498 | 0.725 | 0.428 | 40 of 46 | 45 of 46 | 0.681 |
| Avocado · volume | 54 | 1.448 | 1.381 | 1.178 | 0.765 | 12 of 54 | 19 of 54 | 0.677 |
| Avocado · average price | 1 | 0.494 | 0.494 | 0.727 | 0.350 | 1 of 1 | 1 of 1 | 0.903 |
| Rossmann · total + stores | 201 | 0.500 | 0.538 | 0.777 | 0.378 | 184 of 201 | 187 of 201 | 0.590 |
| Favorita · total + stores | 55 | 0.767 | 0.891 | 0.839 | 0.666 | 35 of 55 | 39 of 55 | 0.731 |
| Favorita · store × family | 200 | 0.880 | 1.025 | 1.020 | 0.794 | 139 of 200 | 116 of 200 | 0.797 |
| Store Item · total + stores | 11 | 1.586 | 1.585 | 7.129 | 1.031 | 11 of 11 | 1 of 11 | 0.699 |
| Store Item · store × item | 200 | 0.962 | 1.053 | 2.007 | 0.729 | 188 of 200 | 106 of 200 | 0.777 |

The last column is the score the app shows (its backtest inside the training data). Comparing it with the held-out median shows how much the in-app score flatters the real accuracy.

![Selected model vs seasonal naive, per series](images/fig2_selected_vs_seasonal_naive.png)

## Models across all series

| Model | Median held-out MASE | Best in hindsight on | Selected on | Series trained |
|---|---|---|---|---|
| Prophet | 0.751 | 238 | 279 | 780 |
| Ensemble (top 3) | 0.866 | 40 | 240 | 780 |
| SARIMA | 0.880 | 102 | 59 | 780 |
| SARIMAX | 0.887 | 72 | 32 | 780 |
| MSTL | 0.896 | 125 | 8 | 780 |
| Theta | 0.932 | 48 | 34 | 780 |
| Holt-Winters | 0.945 | 34 | 32 | 780 |
| AutoETS | 0.962 | 32 | 32 | 767 |
| Seasonal naive | 1.024 | 18 | 11 | 780 |
| XGBoost | 1.153 | 5 | 2 | 780 |
| Random forest | 1.176 | 9 | 2 | 780 |
| ARIMA | 1.225 | 27 | 28 | 780 |
| SVM | 1.228 | 8 | 4 | 780 |
| Moving average | 1.231 | 11 | 4 | 780 |
| Croston (SBA) | 1.234 | 7 | 7 | 780 |
| Exp. smoothing | 1.274 | 4 | 6 | 780 |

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
| Rossmann · total + stores | All rows (total) | 1,017,209 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.483 | 0.771 | SARIMA (0.322) | 0.611 | 40 |
| Rossmann · total + stores | Store 8 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.570 | 0.941 | MSTL (0.334) | 0.553 | 98 |
| Rossmann · total + stores | Store 25 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.453 | 0.734 | SARIMAX (0.332) | 0.540 | 42 |
| Rossmann · total + stores | Store 33 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.456 | 0.840 | SARIMA (0.365) | 0.588 | 35 |
| Rossmann · total + stores | Store 37 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.491 | 0.655 | MSTL (0.358) | 0.468 | 62 |
| Rossmann · total + stores | Store 39 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.553 | 0.720 | SARIMAX (0.356) | 0.790 | 48 |
| Rossmann · total + stores | Store 43 | 942 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.349 | 0.769 | SARIMA (0.297) | 0.557 | 93 |
| Rossmann · total + stores | Store 61 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.610 | 0.820 | SARIMA (0.531) | 0.738 | 38 |
| Rossmann · total + stores | Store 63 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.545 | 0.931 | MSTL (0.364) | 0.537 | 39 |
| Rossmann · total + stores | Store 66 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.516 | 0.730 | Ensemble (top 3) (0.508) | 0.673 | 95 |
| Rossmann · total + stores | Store 76 | 758 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.642 | 0.860 | SARIMAX (0.608) | 0.815 | 63 |
| Rossmann · total + stores | Store 80 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.458 | 0.713 | MSTL (0.447) | 0.642 | 37 |
| Rossmann · total + stores | Store 82 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.483 | 0.757 | SARIMA (0.359) | 0.548 | 43 |
| Rossmann · total + stores | Store 83 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.396 | 0.777 | SARIMAX (0.396) | 0.591 | 43 |
| Rossmann · total + stores | Store 88 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.493 | 0.746 | SARIMA (0.370) | 0.460 | 57 |
| Rossmann · total + stores | Store 95 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.468 | 0.586 | MSTL (0.323) | 0.470 | 55 |
| Rossmann · total + stores | Store 98 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.555 | 1.071 | SARIMA (0.358) | 0.667 | 47 |
| Rossmann · total + stores | Store 116 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.398 | 0.694 | SARIMA (0.256) | 0.559 | 37 |
| Rossmann · total + stores | Store 119 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.356 | 0.892 | MSTL (0.266) | 0.636 | 60 |
| Rossmann · total + stores | Store 120 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.488 | 0.877 | SARIMA (0.353) | 0.626 | 46 |
| Rossmann · total + stores | Store 129 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.263 | 0.890 | AutoETS (0.651) | 0.793 | 38 |
| Rossmann · total + stores | Store 132 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.292 | 1.011 | AutoETS (0.744) | 0.962 | 89 |
| Rossmann · total + stores | Store 136 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.995 | 0.765 | SARIMAX (0.573) | 0.691 | 64 |
| Rossmann · total + stores | Store 142 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.376 | 0.663 | SARIMAX (0.271) | 0.594 | 38 |
| Rossmann · total + stores | Store 145 | 758 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 1.183 | 0.755 | SARIMAX (0.597) | 0.598 | 51 |
| Rossmann · total + stores | Store 151 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.423 | 0.761 | SARIMA (0.356) | 0.495 | 44 |
| Rossmann · total + stores | Store 158 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.529 | 0.712 | Prophet (0.529) | 0.616 | 89 |
| Rossmann · total + stores | Store 161 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.500 | 0.811 | SARIMAX (0.386) | 0.693 | 37 |
| Rossmann · total + stores | Store 168 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.538 | 0.662 | SARIMA (0.445) | 0.517 | 39 |
| Rossmann · total + stores | Store 172 | 758 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.564 | 0.720 | Holt-Winters (0.564) | 0.872 | 96 |
| Rossmann · total + stores | Store 177 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.531 | 0.929 | SARIMA (0.379) | 0.527 | 62 |
| Rossmann · total + stores | Store 181 | 758 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.605 | 0.930 | SARIMA (0.605) | 0.729 | 39 |
| Rossmann · total + stores | Store 184 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.466 | 0.624 | SARIMAX (0.330) | 0.574 | 41 |
| Rossmann · total + stores | Store 187 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.441 | 0.888 | SARIMA (0.354) | 0.586 | 46 |
| Rossmann · total + stores | Store 188 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.676 | 0.836 | SARIMA (0.502) | 0.570 | 55 |
| Rossmann · total + stores | Store 189 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.435 | 0.708 | SARIMA (0.371) | 0.587 | 52 |
| Rossmann · total + stores | Store 204 | 758 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.549 | 0.649 | SARIMAX (0.534) | 0.840 | 48 |
| Rossmann · total + stores | Store 216 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.367 | 0.670 | SARIMA (0.304) | 0.481 | 36 |
| Rossmann · total + stores | Store 226 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.464 | 0.644 | SARIMA (0.328) | 0.597 | 52 |
| Rossmann · total + stores | Store 227 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.433 | 0.741 | SARIMA (0.347) | 0.566 | 40 |
| Rossmann · total + stores | Store 243 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.271 | 0.823 | SARIMA (0.571) | 0.658 | 41 |
| Rossmann · total + stores | Store 249 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.509 | 1.033 | SARIMA (0.408) | 0.568 | 90 |
| Rossmann · total + stores | Store 254 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.543 | 0.631 | SARIMA (0.401) | 0.615 | 55 |
| Rossmann · total + stores | Store 264 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.405 | 0.813 | SARIMAX (0.405) | 0.554 | 34 |
| Rossmann · total + stores | Store 265 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.523 | 0.892 | SARIMA (0.460) | 0.657 | 61 |
| Rossmann · total + stores | Store 285 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.367 | 0.675 | SARIMA (0.367) | 0.651 | 42 |
| Rossmann · total + stores | Store 292 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 3.089 | 6.863 | ARIMA (2.629) | 1.062 | 92 |
| Rossmann · total + stores | Store 293 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.494 | 0.767 | MSTL (0.233) | 0.525 | 38 |
| Rossmann · total + stores | Store 301 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.438 | 0.750 | MSTL (0.330) | 0.596 | 38 |
| Rossmann · total + stores | Store 314 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.447 | 0.590 | SARIMAX (0.340) | 0.574 | 93 |
| Rossmann · total + stores | Store 320 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.498 | 0.806 | MSTL (0.388) | 0.575 | 45 |
| Rossmann · total + stores | Store 328 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.482 | 0.698 | SARIMA (0.263) | 0.644 | 38 |
| Rossmann · total + stores | Store 334 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.420 | 0.624 | SARIMA (0.321) | 0.570 | 44 |
| Rossmann · total + stores | Store 340 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.530 | 0.954 | MSTL (0.459) | 0.588 | 44 |
| Rossmann · total + stores | Store 348 | 758 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.484 | 0.740 | SARIMA (0.484) | 0.720 | 37 |
| Rossmann · total + stores | Store 353 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.629 | 0.935 | MSTL (0.592) | 0.861 | 60 |
| Rossmann · total + stores | Store 359 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.337 | 0.681 | SARIMAX (0.316) | 0.617 | 45 |
| Rossmann · total + stores | Store 363 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.500 | 0.928 | MSTL (0.349) | 0.594 | 36 |
| Rossmann · total + stores | Store 365 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.857 | 0.837 | SARIMA (0.627) | 0.698 | 61 |
| Rossmann · total + stores | Store 367 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.362 | 0.923 | SARIMA (0.301) | 0.524 | 45 |
| Rossmann · total + stores | Store 378 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.578 | 0.885 | SARIMAX (0.509) | 0.725 | 42 |
| Rossmann · total + stores | Store 380 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.442 | 0.712 | SARIMA (0.362) | 0.586 | 65 |
| Rossmann · total + stores | Store 381 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.481 | 0.703 | MSTL (0.297) | 0.542 | 53 |
| Rossmann · total + stores | Store 391 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.436 | 0.844 | SARIMAX (0.287) | 0.577 | 39 |
| Rossmann · total + stores | Store 399 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.287 | 1.120 | AutoETS (0.694) | 0.914 | 64 |
| Rossmann · total + stores | Store 402 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.580 | 0.702 | MSTL (0.356) | 0.495 | 42 |
| Rossmann · total + stores | Store 403 | 942 | 942 | 2015-07-02 – 2015-07-31 | Theta | 0.568 | 0.555 | SARIMA (0.374) | 0.620 | 84 |
| Rossmann · total + stores | Store 404 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.547 | 0.763 | SARIMAX (0.460) | 0.593 | 38 |
| Rossmann · total + stores | Store 420 | 758 | 942 | 2015-07-02 – 2015-07-31 | AutoETS | 0.600 | 0.691 | SARIMAX (0.535) | 0.956 | 40 |
| Rossmann · total + stores | Store 421 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.532 | 0.667 | MSTL (0.489) | 0.545 | 73 |
| Rossmann · total + stores | Store 422 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.432 | 0.791 | MSTL (0.429) | 0.547 | 62 |
| Rossmann · total + stores | Store 427 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.432 | 1.117 | SARIMAX (0.778) | 0.738 | 37 |
| Rossmann · total + stores | Store 429 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.091 | 0.715 | SARIMAX (0.505) | 0.679 | 45 |
| Rossmann · total + stores | Store 433 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.583 | 0.836 | MSTL (0.498) | 0.574 | 44 |
| Rossmann · total + stores | Store 436 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.460 | 0.616 | MSTL (0.340) | 0.471 | 55 |
| Rossmann · total + stores | Store 438 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.493 | 1.027 | SARIMA (0.356) | 0.502 | 59 |
| Rossmann · total + stores | Store 439 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.466 | 0.788 | MSTL (0.312) | 0.513 | 44 |
| Rossmann · total + stores | Store 442 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.557 | 0.690 | SARIMA (0.373) | 0.525 | 37 |
| Rossmann · total + stores | Store 452 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.530 | 0.868 | MSTL (0.281) | 0.490 | 53 |
| Rossmann · total + stores | Store 453 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.803 | 1.375 | MSTL (0.714) | 0.639 | 41 |
| Rossmann · total + stores | Store 456 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.529 | 0.876 | SARIMAX (0.337) | 0.593 | 41 |
| Rossmann · total + stores | Store 458 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.412 | 0.665 | SARIMA (0.328) | 0.595 | 91 |
| Rossmann · total + stores | Store 461 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.485 | 0.770 | SARIMAX (0.441) | 0.635 | 54 |
| Rossmann · total + stores | Store 463 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.513 | 0.817 | SARIMA (0.397) | 0.588 | 36 |
| Rossmann · total + stores | Store 465 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.507 | 0.617 | SARIMA (0.331) | 0.598 | 63 |
| Rossmann · total + stores | Store 469 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.561 | 0.927 | MSTL (0.274) | 0.530 | 37 |
| Rossmann · total + stores | Store 472 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.434 | 0.939 | SARIMA (0.434) | 0.582 | 93 |
| Rossmann · total + stores | Store 473 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.481 | 0.643 | SARIMA (0.308) | 0.541 | 39 |
| Rossmann · total + stores | Store 479 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.533 | 0.657 | MSTL (0.446) | 0.516 | 31 |
| Rossmann · total + stores | Store 483 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.459 | 0.875 | SARIMA (0.329) | 0.484 | 97 |
| Rossmann · total + stores | Store 488 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.475 | 0.767 | SARIMA (0.442) | 0.558 | 60 |
| Rossmann · total + stores | Store 490 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.657 | 0.726 | AutoETS (0.643) | 0.858 | 38 |
| Rossmann · total + stores | Store 492 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.240 | 0.745 | SARIMAX (0.465) | 0.756 | 36 |
| Rossmann · total + stores | Store 504 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.424 | 0.961 | MSTL (0.282) | 0.561 | 42 |
| Rossmann · total + stores | Store 515 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.612 | 0.800 | MSTL (0.480) | 0.570 | 51 |
| Rossmann · total + stores | Store 521 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.443 | 0.635 | SARIMA (0.269) | 0.610 | 53 |
| Rossmann · total + stores | Store 527 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.616 | 0.856 | MSTL (0.472) | 0.647 | 38 |
| Rossmann · total + stores | Store 532 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.421 | 0.743 | SARIMAX (0.378) | 0.666 | 31 |
| Rossmann · total + stores | Store 543 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.235 | 0.797 | SARIMA (0.235) | 0.492 | 58 |
| Rossmann · total + stores | Store 546 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.411 | 0.846 | Prophet (0.411) | 0.676 | 35 |
| Rossmann · total + stores | Store 547 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.756 | 0.741 | SARIMAX (0.668) | 0.956 | 44 |
| Rossmann · total + stores | Store 549 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.482 | 0.649 | MSTL (0.355) | 0.629 | 95 |
| Rossmann · total + stores | Store 562 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.404 | 0.763 | MSTL (0.343) | 0.464 | 56 |
| Rossmann · total + stores | Store 572 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.465 | 0.845 | SARIMA (0.363) | 0.577 | 35 |
| Rossmann · total + stores | Store 580 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.465 | 0.645 | MSTL (0.363) | 0.535 | 53 |
| Rossmann · total + stores | Store 587 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.017 | 0.924 | SARIMAX (0.629) | 0.938 | 40 |
| Rossmann · total + stores | Store 589 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.450 | 0.601 | Ensemble (top 3) (0.432) | 0.646 | 92 |
| Rossmann · total + stores | Store 592 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.296 | 0.739 | SARIMA (0.296) | 0.595 | 38 |
| Rossmann · total + stores | Store 598 | 758 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.547 | 0.766 | SARIMA (0.507) | 0.749 | 41 |
| Rossmann · total + stores | Store 600 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.584 | 0.977 | MSTL (0.335) | 0.557 | 92 |
| Rossmann · total + stores | Store 601 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.485 | 0.784 | SARIMA (0.295) | 0.603 | 63 |
| Rossmann · total + stores | Store 604 | 758 | 942 | 2015-07-02 – 2015-07-31 | Theta | 0.531 | 0.583 | SARIMAX (0.477) | 0.691 | 36 |
| Rossmann · total + stores | Store 606 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.293 | 0.746 | SARIMAX (0.293) | 0.581 | 44 |
| Rossmann · total + stores | Store 630 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.383 | 0.482 | SARIMA (0.303) | 0.459 | 42 |
| Rossmann · total + stores | Store 635 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.484 | 0.803 | SARIMA (0.282) | 0.466 | 55 |
| Rossmann · total + stores | Store 644 | 758 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.513 | 0.739 | SARIMA (0.507) | 0.657 | 40 |
| Rossmann · total + stores | Store 646 | 758 | 942 | 2015-07-02 – 2015-07-31 | AutoETS | 0.586 | 0.665 | SARIMA (0.569) | 0.778 | 47 |
| Rossmann · total + stores | Store 654 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.498 | 0.787 | MSTL (0.346) | 0.487 | 39 |
| Rossmann · total + stores | Store 664 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.511 | 0.851 | SARIMA (0.317) | 0.513 | 58 |
| Rossmann · total + stores | Store 666 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.602 | 0.842 | MSTL (0.434) | 0.554 | 42 |
| Rossmann · total + stores | Store 667 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.532 | 0.718 | MSTL (0.337) | 0.503 | 43 |
| Rossmann · total + stores | Store 668 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.492 | 0.797 | MSTL (0.307) | 0.550 | 85 |
| Rossmann · total + stores | Store 672 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.479 | 0.592 | MSTL (0.272) | 0.483 | 48 |
| Rossmann · total + stores | Store 673 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.595 | 0.919 | MSTL (0.475) | 0.651 | 36 |
| Rossmann · total + stores | Store 680 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.586 | 0.837 | MSTL (0.402) | 0.550 | 59 |
| Rossmann · total + stores | Store 681 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.546 | 0.886 | Prophet (0.546) | 0.663 | 41 |
| Rossmann · total + stores | Store 683 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.428 | 0.794 | SARIMAX (0.349) | 0.534 | 87 |
| Rossmann · total + stores | Store 692 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.445 | 0.702 | SARIMA (0.390) | 0.566 | 36 |
| Rossmann · total + stores | Store 694 | 758 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.683 | 0.960 | SARIMA (0.615) | 0.819 | 39 |
| Rossmann · total + stores | Store 698 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.531 | 1.045 | MSTL (0.351) | 0.827 | 71 |
| Rossmann · total + stores | Store 701 | 758 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.701 | 1.003 | SARIMAX (0.696) | 0.741 | 65 |
| Rossmann · total + stores | Store 708 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.523 | 0.995 | SARIMA (0.523) | 0.788 | 32 |
| Rossmann · total + stores | Store 709 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.356 | 0.895 | MSTL (0.278) | 0.645 | 39 |
| Rossmann · total + stores | Store 710 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.576 | 1.179 | SARIMAX (0.929) | 0.803 | 46 |
| Rossmann · total + stores | Store 716 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.706 | 0.778 | SARIMAX (0.611) | 0.726 | 55 |
| Rossmann · total + stores | Store 723 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.676 | 0.783 | SARIMA (0.484) | 0.678 | 55 |
| Rossmann · total + stores | Store 725 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.542 | 0.754 | MSTL (0.432) | 0.559 | 42 |
| Rossmann · total + stores | Store 726 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.449 | 0.676 | MSTL (0.311) | 0.475 | 33 |
| Rossmann · total + stores | Store 728 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.414 | 0.806 | Prophet (0.414) | 0.635 | 56 |
| Rossmann · total + stores | Store 732 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.642 | 1.389 | Prophet (0.642) | 0.706 | 47 |
| Rossmann · total + stores | Store 735 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.457 | 0.626 | SARIMA (0.362) | 0.474 | 44 |
| Rossmann · total + stores | Store 752 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.537 | 0.646 | SARIMAX (0.406) | 0.544 | 94 |
| Rossmann · total + stores | Store 757 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.577 | 0.821 | Prophet (0.577) | 0.627 | 57 |
| Rossmann · total + stores | Store 760 | 942 | 942 | 2015-07-02 – 2015-07-31 | Theta | 0.495 | 0.530 | MSTL (0.389) | 0.791 | 37 |
| Rossmann · total + stores | Store 766 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.607 | 0.760 | SARIMAX (0.565) | 0.841 | 65 |
| Rossmann · total + stores | Store 771 | 758 | 942 | 2015-07-02 – 2015-07-31 | AutoETS | 0.630 | 0.698 | Ensemble (top 3) (0.622) | 0.844 | 47 |
| Rossmann · total + stores | Store 776 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.571 | 0.728 | SARIMA (0.378) | 0.570 | 96 |
| Rossmann · total + stores | Store 784 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.327 | 0.852 | SARIMAX (0.289) | 0.576 | 36 |
| Rossmann · total + stores | Store 785 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.660 | 0.767 | MSTL (0.541) | 0.591 | 38 |
| Rossmann · total + stores | Store 787 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.451 | 0.751 | MSTL (0.316) | 0.507 | 81 |
| Rossmann · total + stores | Store 789 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.513 | 0.723 | Prophet (0.513) | 0.703 | 63 |
| Rossmann · total + stores | Store 791 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.627 | 0.913 | SARIMA (0.362) | 0.685 | 36 |
| Rossmann · total + stores | Store 798 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.450 | 0.754 | MSTL (0.347) | 0.519 | 43 |
| Rossmann · total + stores | Store 802 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.518 | 0.732 | MSTL (0.393) | 0.547 | 43 |
| Rossmann · total + stores | Store 804 | 758 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 1.004 | 0.813 | SARIMAX (0.615) | 0.838 | 60 |
| Rossmann · total + stores | Store 811 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.432 | 0.800 | SARIMA (0.389) | 0.584 | 59 |
| Rossmann · total + stores | Store 813 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.513 | 0.743 | Theta (0.481) | 0.628 | 42 |
| Rossmann · total + stores | Store 818 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.494 | 0.777 | SARIMA (0.281) | 0.550 | 37 |
| Rossmann · total + stores | Store 820 | 758 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.789 | 0.950 | SARIMA (0.751) | 0.821 | 54 |
| Rossmann · total + stores | Store 832 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.476 | 0.738 | SARIMA (0.464) | 0.599 | 42 |
| Rossmann · total + stores | Store 835 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.495 | 0.858 | SARIMA (0.321) | 0.575 | 43 |
| Rossmann · total + stores | Store 837 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.382 | 0.791 | SARIMAX (0.348) | 0.794 | 84 |
| Rossmann · total + stores | Store 840 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.518 | 0.659 | SARIMAX (0.380) | 0.582 | 51 |
| Rossmann · total + stores | Store 843 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.505 | 0.941 | MSTL (0.377) | 0.545 | 33 |
| Rossmann · total + stores | Store 844 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.492 | 0.815 | SARIMA (0.286) | 0.570 | 64 |
| Rossmann · total + stores | Store 847 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.503 | 0.666 | MSTL (0.426) | 0.476 | 41 |
| Rossmann · total + stores | Store 849 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.475 | 0.722 | MSTL (0.327) | 0.543 | 88 |
| Rossmann · total + stores | Store 861 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.478 | 0.807 | Ensemble (top 3) (0.471) | 0.637 | 35 |
| Rossmann · total + stores | Store 871 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.608 | 0.831 | SARIMA (0.604) | 0.733 | 38 |
| Rossmann · total + stores | Store 875 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.438 | 0.661 | SARIMA (0.235) | 0.666 | 90 |
| Rossmann · total + stores | Store 880 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.593 | 0.686 | SARIMA (0.558) | 0.651 | 58 |
| Rossmann · total + stores | Store 890 | 758 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 3.349 | 0.986 | SARIMAX (0.657) | 0.857 | 39 |
| Rossmann · total + stores | Store 901 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.529 | 0.929 | MSTL (0.345) | 0.572 | 40 |
| Rossmann · total + stores | Store 905 | 942 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.345 | 0.677 | Holt-Winters (0.345) | 0.492 | 45 |
| Rossmann · total + stores | Store 906 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.413 | 0.582 | Holt-Winters (0.354) | 0.570 | 48 |
| Rossmann · total + stores | Store 908 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.422 | 0.900 | SARIMA (0.230) | 0.524 | 58 |
| Rossmann · total + stores | Store 913 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.359 | 0.669 | SARIMA (0.294) | 0.540 | 40 |
| Rossmann · total + stores | Store 933 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.405 | 0.752 | MSTL (0.384) | 0.512 | 35 |
| Rossmann · total + stores | Store 937 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.573 | 0.815 | SARIMA (0.250) | 0.578 | 53 |
| Rossmann · total + stores | Store 948 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.450 | 0.796 | Ensemble (top 3) (0.427) | 0.916 | 37 |
| Rossmann · total + stores | Store 966 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMA | 0.305 | 0.632 | SARIMAX (0.293) | 0.591 | 44 |
| Rossmann · total + stores | Store 979 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.466 | 0.843 | SARIMA (0.296) | 0.539 | 96 |
| Rossmann · total + stores | Store 981 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.479 | 0.643 | MSTL (0.320) | 0.455 | 53 |
| Rossmann · total + stores | Store 986 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.415 | 0.794 | SARIMAX (0.308) | 0.541 | 34 |
| Rossmann · total + stores | Store 1024 | 942 | 942 | 2015-07-02 – 2015-07-31 | SARIMAX | 0.413 | 0.778 | SARIMA (0.318) | 0.482 | 63 |
| Rossmann · total + stores | Store 1029 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.351 | 0.780 | SARIMA (0.312) | 0.498 | 45 |
| Rossmann · total + stores | Store 1038 | 758 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 1.722 | 0.647 | SARIMA (0.516) | 0.725 | 100 |
| Rossmann · total + stores | Store 1040 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.485 | 0.781 | SARIMA (0.385) | 0.571 | 37 |
| Rossmann · total + stores | Store 1043 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.481 | 0.582 | MSTL (0.377) | 0.421 | 32 |
| Rossmann · total + stores | Store 1049 | 758 | 942 | 2015-07-02 – 2015-07-31 | Theta | 0.858 | 1.115 | SARIMAX (0.602) | 0.830 | 96 |
| Rossmann · total + stores | Store 1051 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.453 | 1.019 | SARIMA (0.412) | 0.620 | 54 |
| Rossmann · total + stores | Store 1053 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.446 | 0.833 | SARIMAX (0.278) | 0.468 | 35 |
| Rossmann · total + stores | Store 1056 | 758 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.982 | 1.230 | SARIMA (0.796) | 0.999 | 47 |
| Rossmann · total + stores | Store 1066 | 942 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.625 | 0.736 | SARIMAX (0.495) | 0.590 | 40 |
| Rossmann · total + stores | Store 1069 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.542 | 0.764 | MSTL (0.406) | 0.481 | 52 |
| Rossmann · total + stores | Store 1072 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.500 | 0.641 | SARIMA (0.325) | 0.659 | 55 |
| Rossmann · total + stores | Store 1073 | 942 | 942 | 2015-07-02 – 2015-07-31 | Ensemble (top 3) | 0.991 | 1.541 | MSTL (0.651) | 1.244 | 43 |
| Rossmann · total + stores | Store 1082 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.541 | 0.574 | MSTL (0.294) | 0.484 | 36 |
| Rossmann · total + stores | Store 1087 | 942 | 942 | 2015-07-02 – 2015-07-31 | Prophet | 0.481 | 0.798 | SARIMA (0.320) | 0.585 | 55 |
| Rossmann · total + stores | Store 1094 | 758 | 942 | 2015-07-02 – 2015-07-31 | AutoETS | 0.748 | 1.029 | SARIMAX (0.714) | 0.969 | 48 |
| Rossmann · total + stores | Store 1111 | 942 | 942 | 2015-07-02 – 2015-07-31 | Holt-Winters | 0.484 | 0.862 | SARIMAX (0.411) | 0.598 | 46 |
| Favorita · total + stores | All rows (total) | 3,000,888 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.683 | 0.690 | MSTL (0.598) | 0.651 | 144 |
| Favorita · total + stores | store_nbr 1 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.776 | 0.737 | Seasonal naive (0.737) | 0.598 | 100 |
| Favorita · total + stores | store_nbr 2 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.644 | 0.698 | MSTL (0.625) | 0.558 | 53 |
| Favorita · total + stores | store_nbr 3 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.644 | 0.713 | Holt-Winters (0.582) | 0.778 | 87 |
| Favorita · total + stores | store_nbr 4 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.672 | 0.646 | Theta (0.633) | 0.621 | 71 |
| Favorita · total + stores | store_nbr 5 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.637 | 0.673 | MSTL (0.595) | 0.516 | 117 |
| Favorita · total + stores | store_nbr 6 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.704 | 0.519 | Seasonal naive (0.519) | 0.617 | 59 |
| Favorita · total + stores | store_nbr 7 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.554 | 0.681 | Ensemble (top 3) (0.554) | 0.688 | 57 |
| Favorita · total + stores | store_nbr 8 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.884 | 0.722 | Holt-Winters (0.666) | 0.693 | 100 |
| Favorita · total + stores | store_nbr 9 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.588 | 0.634 | MSTL (0.480) | 0.450 | 67 |
| Favorita · total + stores | store_nbr 10 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.940 | 1.027 | SARIMAX (0.761) | 0.528 | 61 |
| Favorita · total + stores | store_nbr 11 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.594 | 0.677 | MSTL (0.549) | 0.468 | 52 |
| Favorita · total + stores | store_nbr 12 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.936 | 0.927 | SARIMA (0.900) | 0.646 | 67 |
| Favorita · total + stores | store_nbr 13 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.805 | 0.822 | SARIMA (0.749) | 0.594 | 89 |
| Favorita · total + stores | store_nbr 14 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.136 | 1.182 | MSTL (1.078) | 0.888 | 86 |
| Favorita · total + stores | store_nbr 15 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.669 | 0.565 | Seasonal naive (0.565) | 0.578 | 90 |
| Favorita · total + stores | store_nbr 16 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.767 | 0.941 | SARIMA (0.749) | 1.211 | 57 |
| Favorita · total + stores | store_nbr 17 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.735 | 0.629 | Seasonal naive (0.629) | 0.859 | 110 |
| Favorita · total + stores | store_nbr 18 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.659 | 0.670 | Holt-Winters (0.659) | 0.753 | 68 |
| Favorita · total + stores | store_nbr 19 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.718 | 0.950 | SARIMAX (0.666) | 0.603 | 69 |
| Favorita · total + stores | store_nbr 20 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.383 | 1.324 | SARIMAX (1.224) | 1.019 | 136 |
| Favorita · total + stores | store_nbr 21 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 2.512 | 2.071 | SARIMAX (1.842) | 1.183 | 100 |
| Favorita · total + stores | store_nbr 22 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.887 | 1.990 | Random forest (1.478) | 1.117 | 73 |
| Favorita · total + stores | store_nbr 23 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.562 | 0.568 | AutoETS (0.562) | 0.598 | 99 |
| Favorita · total + stores | store_nbr 24 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.717 | 0.814 | MSTL (0.547) | 0.655 | 54 |
| Favorita · total + stores | store_nbr 25 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Seasonal naive | 0.946 | 0.946 | Ensemble (top 3) (0.575) | 0.463 | 127 |
| Favorita · total + stores | store_nbr 26 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.615 | 0.875 | Ensemble (top 3) (0.609) | 0.573 | 58 |
| Favorita · total + stores | store_nbr 27 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 1.026 | 1.210 | AutoETS (1.026) | 0.929 | 63 |
| Favorita · total + stores | store_nbr 28 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.127 | 0.996 | MSTL (0.968) | 0.731 | 160 |
| Favorita · total + stores | store_nbr 29 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.443 | 1.661 | Ensemble (top 3) (1.443) | 1.228 | 102 |
| Favorita · total + stores | store_nbr 30 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.540 | 3.754 | Prophet (1.540) | 1.646 | 62 |
| Favorita · total + stores | store_nbr 31 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.879 | 1.125 | SARIMAX (0.839) | 0.607 | 54 |
| Favorita · total + stores | store_nbr 32 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.989 | 2.131 | Ensemble (top 3) (0.989) | 1.320 | 77 |
| Favorita · total + stores | store_nbr 33 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.658 | 0.657 | Seasonal naive (0.657) | 0.749 | 81 |
| Favorita · total + stores | store_nbr 34 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.515 | 0.655 | Ensemble (top 3) (0.509) | 0.513 | 84 |
| Favorita · total + stores | store_nbr 35 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.645 | 0.839 | Ensemble (top 3) (0.645) | 0.567 | 90 |
| Favorita · total + stores | store_nbr 36 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.986 | 1.099 | SARIMAX (0.795) | 0.755 | 48 |
| Favorita · total + stores | store_nbr 37 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.013 | 0.942 | MSTL (0.792) | 0.538 | 78 |
| Favorita · total + stores | store_nbr 38 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.343 | 2.110 | SARIMA (1.228) | 0.830 | 58 |
| Favorita · total + stores | store_nbr 39 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.948 | 1.120 | Moving average (0.911) | 0.836 | 71 |
| Favorita · total + stores | store_nbr 40 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.511 | 1.480 | MSTL (1.310) | 0.871 | 165 |
| Favorita · total + stores | store_nbr 41 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.133 | 1.624 | Prophet (1.133) | 1.300 | 94 |
| Favorita · total + stores | store_nbr 42 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.630 | 2.018 | Ensemble (top 3) (1.630) | 1.021 | 66 |
| Favorita · total + stores | store_nbr 43 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | MSTL | 1.136 | 0.997 | Ensemble (top 3) (0.841) | 1.016 | 116 |
| Favorita · total + stores | store_nbr 44 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.660 | 0.624 | MSTL (0.611) | 0.616 | 55 |
| Favorita · total + stores | store_nbr 45 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.559 | 0.695 | Holt-Winters (0.546) | 0.700 | 137 |
| Favorita · total + stores | store_nbr 46 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.688 | 0.673 | MSTL (0.593) | 0.759 | 50 |
| Favorita · total + stores | store_nbr 47 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.615 | 0.776 | Holt-Winters (0.611) | 0.790 | 58 |
| Favorita · total + stores | store_nbr 48 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.623 | 0.751 | MSTL (0.614) | 0.541 | 98 |
| Favorita · total + stores | store_nbr 49 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.732 | 0.732 | Seasonal naive (0.732) | 0.863 | 76 |
| Favorita · total + stores | store_nbr 50 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.756 | 0.721 | Theta (0.636) | 0.698 | 47 |
| Favorita · total + stores | store_nbr 51 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.659 | 0.702 | SARIMA (0.659) | 0.852 | 50 |
| Favorita · total + stores | store_nbr 52 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Seasonal naive | 10.704 | 10.704 | Holt-Winters (8.038) | 14.338 | 80 |
| Favorita · total + stores | store_nbr 53 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.778 | 0.866 | MSTL (0.774) | 0.848 | 92 |
| Favorita · total + stores | store_nbr 54 | 55,572 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.214 | 1.313 | AutoETS (1.146) | 1.982 | 109 |
| Favorita · store × family | store_family 1 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.682 | 0.768 | Holt-Winters (0.591) | 0.577 | 69 |
| Favorita · store × family | store_family 2 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 1.101 | 1.236 | Prophet (0.899) | 0.565 | 72 |
| Favorita · store × family | store_family 2 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.173 | 1.482 | AutoETS (0.974) | 1.012 | 50 |
| Favorita · store × family | store_family 2 / GROCERY II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.607 | 2.161 | Random forest (1.473) | 0.824 | 88 |
| Favorita · store × family | store_family 3 / AUTOMOTIVE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.638 | 1.020 | Ensemble (top 3) (0.616) | 0.670 | 142 |
| Favorita · store × family | store_family 3 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Moving average | 3.356 | 4.073 | Prophet (3.078) | 4.409 | 92 |
| Favorita · store × family | store_family 3 / BEAUTY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.971 | 1.022 | Prophet (0.772) | 1.094 | 71 |
| Favorita · store × family | store_family 3 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.000 | 0.000 | Prophet (0.000) | 0.430 | 43 |
| Favorita · store × family | store_family 3 / LIQUOR,WINE,BEER | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.454 | 0.507 | SARIMA (0.420) | 0.579 | 65 |
| Favorita · store × family | store_family 3 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.420 | 1.342 | AutoETS (1.248) | 1.157 | 59 |
| Favorita · store × family | store_family 3 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.646 | 0.669 | Ensemble (top 3) (0.646) | 0.640 | 112 |
| Favorita · store × family | store_family 4 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.833 | 0.773 | Prophet (0.677) | 1.046 | 58 |
| Favorita · store × family | store_family 4 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.136 | 0.976 | Seasonal naive (0.976) | 0.960 | 56 |
| Favorita · store × family | store_family 4 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.264 | 1.360 | AutoETS (1.261) | 1.125 | 83 |
| Favorita · store × family | store_family 4 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.157 | 1.222 | ARIMA (1.140) | 1.237 | 84 |
| Favorita · store × family | store_family 4 / PREPARED FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.622 | 0.658 | Random forest (0.476) | 0.559 | 64 |
| Favorita · store × family | store_family 4 / SEAFOOD | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.402 | 0.552 | Prophet (0.370) | 0.556 | 57 |
| Favorita · store × family | store_family 5 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.221 | 1.191 | SARIMA (0.961) | 0.788 | 56 |
| Favorita · store × family | store_family 5 / CLEANING | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.936 | 0.941 | Prophet (0.856) | 0.863 | 107 |
| Favorita · store × family | store_family 5 / LIQUOR,WINE,BEER | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.373 | 0.530 | AutoETS (0.366) | 0.631 | 67 |
| Favorita · store × family | store_family 5 / PRODUCE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.581 | 0.616 | SARIMA (0.581) | 0.614 | 118 |
| Favorita · store × family | store_family 6 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.761 | 0.645 | Seasonal naive (0.645) | 0.813 | 92 |
| Favorita · store × family | store_family 7 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.889 | 0.883 | Prophet (0.768) | 0.686 | 86 |
| Favorita · store × family | store_family 7 / EGGS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.632 | 0.960 | Theta (0.604) | 0.661 | 73 |
| Favorita · store × family | store_family 7 / LAWN AND GARDEN | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.200 | 1.222 | AutoETS (1.159) | 1.079 | 155 |
| Favorita · store × family | store_family 7 / LIQUOR,WINE,BEER | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.468 | 0.490 | AutoETS (0.425) | 0.595 | 88 |
| Favorita · store × family | store_family 7 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.596 | 0.644 | AutoETS (0.554) | 0.448 | 52 |
| Favorita · store × family | store_family 7 / SCHOOL AND OFFICE SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.065 | 1.065 | Holt-Winters (1.057) | 0.664 | 83 |
| Favorita · store × family | store_family 8 / HOME CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.192 | 1.096 | AutoETS (1.086) | 0.731 | 58 |
| Favorita · store × family | store_family 8 / LAWN AND GARDEN | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.164 | 1.095 | AutoETS (0.961) | 1.049 | 160 |
| Favorita · store × family | store_family 8 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.640 | 0.897 | Prophet (0.640) | 0.813 | 73 |
| Favorita · store × family | store_family 8 / SCHOOL AND OFFICE SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 2.176 | 2.176 | MSTL (2.151) | 0.595 | 57 |
| Favorita · store × family | store_family 9 / AUTOMOTIVE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.612 | 0.748 | Theta (0.608) | 0.611 | 148 |
| Favorita · store × family | store_family 9 / CLEANING | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.699 | 0.833 | MSTL (0.612) | 0.398 | 108 |
| Favorita · store × family | store_family 9 / HARDWARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.559 | 0.590 | Prophet (0.559) | 0.612 | 51 |
| Favorita · store × family | store_family 9 / HOME CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.723 | 0.728 | Ensemble (top 3) (0.723) | 0.703 | 56 |
| Favorita · store × family | store_family 9 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.617 | 0.653 | MSTL (0.582) | 0.529 | 74 |
| Favorita · store × family | store_family 9 / SCHOOL AND OFFICE SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Exp. smoothing | 17.584 | 17.482 | SARIMAX (16.657) | 0.432 | 75 |
| Favorita · store × family | store_family 9 / SEAFOOD | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.576 | 0.804 | Moving average (0.538) | 0.812 | 79 |
| Favorita · store × family | store_family 10 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.153 | 1.615 | Prophet (0.838) | 1.087 | 47 |
| Favorita · store × family | store_family 10 / LAWN AND GARDEN | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Exp. smoothing | 0.000 | 0.000 | Exp. smoothing (0.000) | 0.000 | 60 |
| Favorita · store × family | store_family 10 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.909 | 3.430 | Croston (SBA) (1.771) | 2.330 | 71 |
| Favorita · store × family | store_family 10 / PRODUCE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.998 | 1.149 | Theta (0.988) | 0.798 | 55 |
| Favorita · store × family | store_family 11 / BREAD/BAKERY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.475 | 1.597 | Exp. smoothing (1.377) | 0.944 | 130 |
| Favorita · store × family | store_family 12 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.000 | 0.000 | Prophet (0.000) | 0.585 | 59 |
| Favorita · store × family | store_family 12 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 69 |
| Favorita · store × family | store_family 12 / FROZEN FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.462 | 0.563 | SARIMAX (0.457) | 0.467 | 93 |
| Favorita · store × family | store_family 12 / PLAYERS AND ELECTRONICS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.726 | 2.245 | SVM (1.547) | 0.982 | 51 |
| Favorita · store × family | store_family 13 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.904 | 0.898 | Theta (0.898) | 0.810 | 138 |
| Favorita · store × family | store_family 13 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 69 |
| Favorita · store × family | store_family 13 / DELI | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.661 | 1.102 | SARIMAX (0.659) | 0.763 | 78 |
| Favorita · store × family | store_family 13 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.760 | 1.269 | Ensemble (top 3) (0.760) | 0.958 | 107 |
| Favorita · store × family | store_family 13 / HOME APPLIANCES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.127 | 0.759 | Prophet (0.127) | 0.439 | 94 |
| Favorita · store × family | store_family 13 / MAGAZINES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.894 | 2.140 | Croston (SBA) (1.872) | 1.523 | 49 |
| Favorita · store × family | store_family 13 / PERSONAL CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.616 | 0.945 | Prophet (0.616) | 0.633 | 62 |
| Favorita · store × family | store_family 13 / PRODUCE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.068 | 1.171 | Theta (0.964) | 0.918 | 60 |
| Favorita · store × family | store_family 14 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.502 | 0.821 | Prophet (0.473) | 0.519 | 79 |
| Favorita · store × family | store_family 14 / PREPARED FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.756 | 1.026 | SARIMAX (0.755) | 0.954 | 95 |
| Favorita · store × family | store_family 15 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SVM | 0.837 | 0.885 | Moving average (0.825) | 0.779 | 53 |
| Favorita · store × family | store_family 15 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.523 | 0.536 | Holt-Winters (0.496) | 0.558 | 67 |
| Favorita · store × family | store_family 15 / HOME APPLIANCES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.860 | 0.860 | Prophet (0.860) | 0.787 | 81 |
| Favorita · store × family | store_family 15 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.722 | 0.627 | Seasonal naive (0.627) | 0.753 | 60 |
| Favorita · store × family | store_family 16 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 77 |
| Favorita · store × family | store_family 16 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.161 | 1.220 | SARIMA (1.144) | 1.140 | 109 |
| Favorita · store × family | store_family 16 / LIQUOR,WINE,BEER | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.534 | 0.666 | SARIMA (0.494) | 0.728 | 89 |
| Favorita · store × family | store_family 17 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.608 | 0.825 | Theta (0.607) | 0.861 | 62 |
| Favorita · store × family | store_family 17 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 116 |
| Favorita · store × family | store_family 17 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.491 | 0.316 | Seasonal naive (0.316) | 1.161 | 49 |
| Favorita · store × family | store_family 17 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.807 | 1.011 | Holt-Winters (0.807) | 0.770 | 172 |
| Favorita · store × family | store_family 17 / PRODUCE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.433 | 1.295 | Seasonal naive (1.295) | 0.919 | 63 |
| Favorita · store × family | store_family 18 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.413 | 1.658 | Holt-Winters (1.412) | 1.237 | 46 |
| Favorita · store × family | store_family 18 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.088 | 1.218 | SARIMA (1.080) | 0.699 | 134 |
| Favorita · store × family | store_family 18 / MAGAZINES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.184 | 1.832 | Ensemble (top 3) (1.184) | 1.259 | 75 |
| Favorita · store × family | store_family 19 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.743 | 0.855 | SARIMA (0.676) | 0.942 | 55 |
| Favorita · store × family | store_family 20 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.518 | 2.756 | Ensemble (top 3) (1.518) | 1.715 | 79 |
| Favorita · store × family | store_family 20 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.104 | 0.841 | Seasonal naive (0.841) | 1.067 | 76 |
| Favorita · store × family | store_family 20 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.912 | 2.105 | XGBoost (1.836) | 1.369 | 49 |
| Favorita · store × family | store_family 20 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 2.556 | 3.258 | Prophet (2.180) | 2.045 | 77 |
| Favorita · store × family | store_family 21 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.266 | 1.653 | Holt-Winters (1.199) | 2.038 | 62 |
| Favorita · store × family | store_family 22 / CLEANING | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 3.150 | 3.262 | Random forest (2.873) | 1.256 | 79 |
| Favorita · store × family | store_family 22 / HOME AND KITCHEN I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.895 | 0.943 | SVM (0.742) | 0.883 | 175 |
| Favorita · store × family | store_family 22 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 2.054 | 2.558 | Prophet (1.596) | 2.075 | 78 |
| Favorita · store × family | store_family 22 / PERSONAL CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.419 | 1.742 | MSTL (1.279) | 1.252 | 61 |
| Favorita · store × family | store_family 23 / HARDWARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 2.675 | 4.395 | Prophet (2.675) | 4.195 | 106 |
| Favorita · store × family | store_family 23 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.329 | 1.773 | Moving average (1.273) | 1.705 | 62 |
| Favorita · store × family | store_family 23 / PLAYERS AND ELECTRONICS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.668 | 2.709 | XGBoost (1.648) | 1.359 | 110 |
| Favorita · store × family | store_family 24 / CELEBRATION | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 1.355 | 1.556 | MSTL (1.238) | 1.142 | 64 |
| Favorita · store × family | store_family 24 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.759 | 0.811 | Ensemble (top 3) (0.759) | 0.796 | 72 |
| Favorita · store × family | store_family 24 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.377 | 1.624 | SVM (1.147) | 1.180 | 107 |
| Favorita · store × family | store_family 25 / AUTOMOTIVE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.158 | 1.202 | SARIMAX (1.152) | 0.920 | 72 |
| Favorita · store × family | store_family 25 / HOME AND KITCHEN I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.643 | 0.685 | SARIMA (0.618) | 0.550 | 55 |
| Favorita · store × family | store_family 25 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.843 | 1.023 | Prophet (0.798) | 0.516 | 63 |
| Favorita · store × family | store_family 26 / AUTOMOTIVE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.998 | 1.281 | Prophet (0.844) | 0.775 | 60 |
| Favorita · store × family | store_family 26 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.000 | 0.000 | SARIMA (0.000) | 0.000 | 53 |
| Favorita · store × family | store_family 26 / DELI | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.756 | 0.847 | SARIMAX (0.656) | 0.635 | 81 |
| Favorita · store × family | store_family 26 / HOME AND KITCHEN I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.096 | 1.096 | Croston (SBA) (0.974) | 1.243 | 63 |
| Favorita · store × family | store_family 26 / HOME APPLIANCES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.305 | 1.196 | Seasonal naive (1.196) | 1.100 | 52 |
| Favorita · store × family | store_family 27 / HOME AND KITCHEN I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Moving average | 2.461 | 3.331 | Prophet (1.085) | 2.075 | 80 |
| Favorita · store × family | store_family 27 / LAWN AND GARDEN | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.497 | 1.997 | MSTL (1.401) | 1.381 | 82 |
| Favorita · store × family | store_family 27 / LIQUOR,WINE,BEER | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.629 | 0.731 | AutoETS (0.626) | 0.547 | 70 |
| Favorita · store × family | store_family 28 / HARDWARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.784 | 0.733 | Prophet (0.713) | 0.806 | 128 |
| Favorita · store × family | store_family 28 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.272 | 1.616 | Holt-Winters (1.258) | 1.068 | 101 |
| Favorita · store × family | store_family 28 / PLAYERS AND ELECTRONICS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 1.118 | 1.301 | Holt-Winters (1.118) | 1.311 | 40 |
| Favorita · store × family | store_family 29 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.898 | 2.169 | SARIMAX (1.849) | 1.424 | 112 |
| Favorita · store × family | store_family 29 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.226 | 1.468 | Ensemble (top 3) (1.226) | 1.111 | 85 |
| Favorita · store × family | store_family 29 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.121 | 1.830 | AutoETS (1.104) | 1.451 | 104 |
| Favorita · store × family | store_family 29 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.390 | 2.801 | Prophet (1.390) | 1.801 | 56 |
| Favorita · store × family | store_family 29 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.198 | 1.701 | Prophet (1.198) | 1.513 | 57 |
| Favorita · store × family | store_family 30 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 79 |
| Favorita · store × family | store_family 30 / CLEANING | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 2.255 | 2.504 | ARIMA (2.133) | 4.169 | 54 |
| Favorita · store × family | store_family 30 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.000 | 1.537 | Ensemble (top 3) (0.990) | 1.105 | 69 |
| Favorita · store × family | store_family 30 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.030 | 1.674 | Prophet (1.030) | 0.879 | 56 |
| Favorita · store × family | store_family 30 / PREPARED FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.726 | 0.948 | SARIMA (0.721) | 0.590 | 59 |
| Favorita · store × family | store_family 31 / BREAD/BAKERY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.862 | 0.924 | SARIMAX (0.848) | 0.649 | 137 |
| Favorita · store × family | store_family 31 / EGGS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.638 | 0.905 | SARIMAX (0.603) | 0.721 | 114 |
| Favorita · store × family | store_family 31 / FROZEN FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.377 | 0.349 | Prophet (0.347) | 0.439 | 60 |
| Favorita · store × family | store_family 31 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.012 | 0.902 | AutoETS (0.795) | 1.575 | 75 |
| Favorita · store × family | store_family 31 / LIQUOR,WINE,BEER | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.433 | 0.323 | AutoETS (0.298) | 0.427 | 78 |
| Favorita · store × family | store_family 31 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.577 | 0.813 | SARIMA (0.535) | 0.514 | 121 |
| Favorita · store × family | store_family 32 / GROCERY II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.114 | 0.827 | Seasonal naive (0.827) | 1.392 | 51 |
| Favorita · store × family | store_family 33 / AUTOMOTIVE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.801 | 0.875 | SARIMA (0.721) | 0.745 | 57 |
| Favorita · store × family | store_family 33 / HOME APPLIANCES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.910 | 1.023 | Prophet (0.910) | 1.347 | 126 |
| Favorita · store × family | store_family 33 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 107 |
| Favorita · store × family | store_family 33 / LAWN AND GARDEN | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Exp. smoothing | 0.000 | 0.000 | Exp. smoothing (0.000) | 0.000 | 48 |
| Favorita · store × family | store_family 33 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.587 | 0.797 | AutoETS (0.569) | 0.744 | 58 |
| Favorita · store × family | store_family 33 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.760 | 0.875 | Theta (0.760) | 0.658 | 64 |
| Favorita · store × family | store_family 34 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 99 |
| Favorita · store × family | store_family 34 / BREAD/BAKERY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.789 | 1.034 | SARIMAX (0.789) | 0.606 | 85 |
| Favorita · store × family | store_family 35 / GROCERY II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 2.137 | 2.315 | Random forest (1.960) | 1.045 | 53 |
| Favorita · store × family | store_family 35 / HOME APPLIANCES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.622 | 1.244 | Prophet (0.622) | 0.893 | 49 |
| Favorita · store × family | store_family 35 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.841 | 1.267 | AutoETS (0.838) | 0.750 | 99 |
| Favorita · store × family | store_family 36 / BEAUTY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.150 | 0.900 | Moving average (0.742) | 1.434 | 64 |
| Favorita · store × family | store_family 36 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.728 | 0.614 | Seasonal naive (0.614) | 0.780 | 79 |
| Favorita · store × family | store_family 36 / FROZEN FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.642 | 0.759 | Theta (0.628) | 0.527 | 131 |
| Favorita · store × family | store_family 36 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.637 | 1.061 | Ensemble (top 3) (0.637) | 0.587 | 78 |
| Favorita · store × family | store_family 36 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Exp. smoothing | 2.103 | 2.624 | XGBoost (1.947) | 1.652 | 63 |
| Favorita · store × family | store_family 38 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.704 | 0.000 | Moving average (0.000) | 0.000 | 56 |
| Favorita · store × family | store_family 38 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.867 | 0.875 | Holt-Winters (0.745) | 0.563 | 74 |
| Favorita · store × family | store_family 38 / GROCERY II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.782 | 0.865 | SARIMAX (0.771) | 0.516 | 137 |
| Favorita · store × family | store_family 38 / HARDWARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.737 | 0.671 | Prophet (0.663) | 0.568 | 55 |
| Favorita · store × family | store_family 38 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.400 | 1.548 | Moving average (1.108) | 1.398 | 53 |
| Favorita · store × family | store_family 39 / HARDWARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.769 | 1.009 | Theta (0.757) | 0.770 | 130 |
| Favorita · store × family | store_family 39 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.045 | 1.269 | ARIMA (1.024) | 0.792 | 79 |
| Favorita · store × family | store_family 39 / PRODUCE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.892 | 1.589 | Prophet (1.231) | 0.851 | 49 |
| Favorita · store × family | store_family 40 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.506 | 1.663 | Prophet (0.506) | 0.586 | 63 |
| Favorita · store × family | store_family 40 / HOME AND KITCHEN I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Exp. smoothing | 0.825 | 1.194 | SVM (0.532) | 1.046 | 57 |
| Favorita · store × family | store_family 40 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.923 | 1.020 | Prophet (0.825) | 1.115 | 67 |
| Favorita · store × family | store_family 40 / MAGAZINES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.433 | 2.006 | AutoETS (1.419) | 1.515 | 118 |
| Favorita · store × family | store_family 40 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.671 | 0.578 | AutoETS (0.536) | 0.669 | 108 |
| Favorita · store × family | store_family 40 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.941 | 1.079 | SARIMAX (0.818) | 0.637 | 54 |
| Favorita · store × family | store_family 41 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 2.479 | 3.966 | Prophet (2.231) | 2.244 | 104 |
| Favorita · store × family | store_family 41 / GROCERY II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 2.227 | 2.603 | MSTL (1.923) | 1.074 | 61 |
| Favorita · store × family | store_family 41 / HOME CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 1.280 | 1.418 | Prophet (0.931) | 1.029 | 106 |
| Favorita · store × family | store_family 42 / BREAD/BAKERY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 2.125 | 2.186 | Prophet (1.696) | 1.556 | 55 |
| Favorita · store × family | store_family 42 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 2.221 | 2.619 | ARIMA (1.920) | 1.583 | 52 |
| Favorita · store × family | store_family 42 / PET SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 2.163 | 3.480 | ARIMA (1.970) | 2.122 | 135 |
| Favorita · store × family | store_family 42 / SCHOOL AND OFFICE SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.509 | 0.509 | Prophet (0.509) | 0.251 | 70 |
| Favorita · store × family | store_family 43 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.115 | 1.335 | ARIMA (1.055) | 1.116 | 62 |
| Favorita · store × family | store_family 43 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 75 |
| Favorita · store × family | store_family 43 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.088 | 1.153 | Prophet (0.935) | 1.285 | 79 |
| Favorita · store × family | store_family 43 / EGGS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 1.115 | 1.244 | SARIMAX (1.086) | 1.018 | 96 |
| Favorita · store × family | store_family 43 / LADIESWEAR | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 104 |
| Favorita · store × family | store_family 44 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 78 |
| Favorita · store × family | store_family 44 / BEAUTY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.975 | 1.217 | Ensemble (top 3) (0.769) | 1.067 | 61 |
| Favorita · store × family | store_family 44 / CLEANING | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.944 | 0.936 | MSTL (0.796) | 0.571 | 93 |
| Favorita · store × family | store_family 44 / HARDWARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.736 | 1.034 | SVM (0.713) | 0.626 | 64 |
| Favorita · store × family | store_family 44 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMAX | 0.870 | 1.377 | Theta (0.767) | 1.056 | 56 |
| Favorita · store × family | store_family 44 / PREPARED FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.368 | 0.535 | Croston (SBA) (0.364) | 0.469 | 159 |
| Favorita · store × family | store_family 45 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.712 | 1.020 | Prophet (0.712) | 0.838 | 85 |
| Favorita · store × family | store_family 45 / POULTRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.618 | 0.585 | Ensemble (top 3) (0.511) | 0.683 | 71 |
| Favorita · store × family | store_family 45 / SCHOOL AND OFFICE SUPPLIES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 48.007 | 49.137 | MSTL (46.873) | 0.339 | 85 |
| Favorita · store × family | store_family 46 / BEAUTY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.059 | 1.398 | Prophet (0.894) | 0.840 | 64 |
| Favorita · store × family | store_family 46 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.128 | 1.128 | Prophet (1.128) | 1.795 | 85 |
| Favorita · store × family | store_family 46 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.870 | 0.793 | Seasonal naive (0.793) | 0.761 | 72 |
| Favorita · store × family | store_family 46 / LAWN AND GARDEN | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 1.402 | 1.679 | AutoETS (1.038) | 1.208 | 62 |
| Favorita · store × family | store_family 46 / MEATS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 0.561 | 0.596 | AutoETS (0.561) | 0.575 | 126 |
| Favorita · store × family | store_family 46 / PLAYERS AND ELECTRONICS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.731 | 1.565 | SARIMAX (1.199) | 1.234 | 71 |
| Favorita · store × family | store_family 47 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 67 |
| Favorita · store × family | store_family 47 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.891 | 1.075 | Prophet (0.869) | 1.136 | 78 |
| Favorita · store × family | store_family 47 / EGGS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.724 | 0.532 | SARIMAX (0.523) | 0.740 | 81 |
| Favorita · store × family | store_family 47 / FROZEN FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.202 | 0.236 | Prophet (0.202) | 0.231 | 84 |
| Favorita · store × family | store_family 47 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.860 | 0.711 | MSTL (0.643) | 0.561 | 89 |
| Favorita · store × family | store_family 48 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 78 |
| Favorita · store × family | store_family 48 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.947 | 1.098 | Theta (0.817) | 0.755 | 60 |
| Favorita · store × family | store_family 48 / BREAD/BAKERY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.725 | 0.705 | Seasonal naive (0.705) | 0.650 | 96 |
| Favorita · store × family | store_family 48 / HOME AND KITCHEN I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Theta | 0.480 | 0.796 | Theta (0.480) | 0.721 | 62 |
| Favorita · store × family | store_family 48 / MAGAZINES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.323 | 1.367 | SARIMAX (1.243) | 1.409 | 46 |
| Favorita · store × family | store_family 49 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Holt-Winters | 0.857 | 0.902 | SARIMA (0.837) | 1.072 | 168 |
| Favorita · store × family | store_family 49 / HOME AND KITCHEN II | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.927 | 2.323 | ARIMA (1.873) | 1.006 | 73 |
| Favorita · store × family | store_family 50 / BEVERAGES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 1.085 | 1.087 | MSTL (1.083) | 0.963 | 62 |
| Favorita · store × family | store_family 50 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 0.989 | 0.888 | Theta (0.875) | 0.769 | 62 |
| Favorita · store × family | store_family 50 / LINGERIE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SVM | 0.557 | 0.737 | Holt-Winters (0.487) | 0.620 | 131 |
| Favorita · store × family | store_family 50 / PRODUCE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | SARIMA | 0.741 | 0.770 | Holt-Winters (0.721) | 0.765 | 78 |
| Favorita · store × family | store_family 52 / BOOKS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 0.000 | 0.000 | ARIMA (0.000) | 0.000 | 67 |
| Favorita · store × family | store_family 52 / GROCERY I | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Seasonal naive | 10.902 | 10.902 | Holt-Winters (7.851) | 14.307 | 77 |
| Favorita · store × family | store_family 52 / PREPARED FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | ARIMA | 14.038 | 13.610 | Holt-Winters (12.957) | 19.707 | 81 |
| Favorita · store × family | store_family 53 / BABY CARE | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Exp. smoothing | 32.922 | 56.652 | Prophet (1.619) | 12.280 | 53 |
| Favorita · store × family | store_family 53 / DAIRY | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | AutoETS | 1.082 | 1.075 | Prophet (0.694) | 1.089 | 90 |
| Favorita · store × family | store_family 54 / FROZEN FOODS | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Ensemble (top 3) | 1.191 | 0.918 | Prophet (0.556) | 0.634 | 64 |
| Favorita · store × family | store_family 54 / HOME APPLIANCES | 1,684 | 1688 | 2017-07-17 – 2017-08-15 | Prophet | 0.239 | 0.836 | Prophet (0.239) | 1.034 | 53 |
| Store Item · total + stores | All rows (total) | 913,000 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 3.109 | 10.018 | AutoETS (0.182) | 0.518 | 78 |
| Store Item · total + stores | store 1 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | MSTL | 1.078 | 6.927 | MSTL (1.078) | 0.708 | 66 |
| Store Item · total + stores | store 2 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | MSTL | 1.031 | 7.610 | MSTL (1.031) | 0.746 | 84 |
| Store Item · total + stores | store 3 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.654 | 7.463 | MSTL (0.943) | 0.755 | 88 |
| Store Item · total + stores | store 4 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | MSTL | 0.871 | 7.129 | MSTL (0.871) | 0.646 | 66 |
| Store Item · total + stores | store 5 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 2.247 | 6.846 | MSTL (1.041) | 0.707 | 129 |
| Store Item · total + stores | store 6 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | MSTL | 1.008 | 6.913 | MSTL (1.008) | 0.762 | 92 |
| Store Item · total + stores | store 7 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 3.436 | 7.094 | MSTL (1.153) | 0.699 | 63 |
| Store Item · total + stores | store 8 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | MSTL | 1.071 | 7.585 | MSTL (1.071) | 0.598 | 95 |
| Store Item · total + stores | store 9 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 2.412 | 7.125 | MSTL (0.916) | 0.697 | 80 |
| Store Item · total + stores | store 10 | 91,300 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.586 | 7.487 | MSTL (1.170) | 0.618 | 134 |
| Store Item · store × item | store_item 1 / 4 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.681 | 1.549 | Prophet (0.681) | 0.694 | 93 |
| Store Item · store × item | store_item 1 / 8 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 1.006 | 2.203 | Prophet (1.006) | 0.832 | 84 |
| Store Item · store × item | store_item 1 / 9 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.086 | 2.289 | Prophet (0.787) | 0.818 | 110 |
| Store Item · store × item | store_item 1 / 11 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.843 | 2.085 | Prophet (0.843) | 0.821 | 68 |
| Store Item · store × item | store_item 1 / 19 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.660 | 1.979 | Prophet (0.660) | 0.743 | 68 |
| Store Item · store × item | store_item 1 / 21 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.770 | 1.681 | Prophet (0.850) | 0.582 | 178 |
| Store Item · store × item | store_item 1 / 23 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.727 | 2.072 | Prophet (0.610) | 0.802 | 97 |
| Store Item · store × item | store_item 1 / 29 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.088 | 2.477 | Prophet (0.590) | 0.888 | 76 |
| Store Item · store × item | store_item 1 / 30 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.578 | 1.481 | Prophet (0.552) | 0.692 | 77 |
| Store Item · store × item | store_item 1 / 33 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.501 | 1.431 | Prophet (0.706) | 0.837 | 78 |
| Store Item · store × item | store_item 1 / 35 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 2.079 | 3.151 | Prophet (0.780) | 0.797 | 119 |
| Store Item · store × item | store_item 1 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.682 | 2.193 | Prophet (0.682) | 0.951 | 101 |
| Store Item · store × item | store_item 1 / 37 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.062 | 1.640 | Prophet (0.717) | 0.940 | 88 |
| Store Item · store × item | store_item 1 / 43 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.915 | 1.386 | Prophet (0.915) | 0.884 | 115 |
| Store Item · store × item | store_item 1 / 45 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.751 | 2.146 | Prophet (0.751) | 0.786 | 83 |
| Store Item · store × item | store_item 1 / 46 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.559 | 2.476 | Prophet (0.559) | 0.824 | 88 |
| Store Item · store × item | store_item 1 / 48 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.601 | 1.696 | Prophet (0.601) | 0.737 | 149 |
| Store Item · store × item | store_item 1 / 49 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.670 | 1.041 | Prophet (0.670) | 0.752 | 106 |
| Store Item · store × item | store_item 2 / 3 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.782 | 1.916 | Prophet (0.782) | 0.784 | 143 |
| Store Item · store × item | store_item 2 / 4 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.706 | 1.687 | Prophet (0.741) | 0.673 | 114 |
| Store Item · store × item | store_item 2 / 5 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.603 | 1.950 | Prophet (0.583) | 0.727 | 72 |
| Store Item · store × item | store_item 2 / 6 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.160 | 2.313 | Prophet (0.675) | 0.910 | 92 |
| Store Item · store × item | store_item 2 / 7 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.877 | 2.194 | Prophet (0.681) | 0.745 | 77 |
| Store Item · store × item | store_item 2 / 9 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.647 | 2.493 | Prophet (0.647) | 0.839 | 88 |
| Store Item · store × item | store_item 2 / 11 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.842 | 2.079 | Prophet (0.842) | 0.701 | 109 |
| Store Item · store × item | store_item 2 / 13 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.677 | 2.613 | Prophet (0.808) | 0.821 | 71 |
| Store Item · store × item | store_item 2 / 21 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 2.203 | 3.021 | Prophet (0.845) | 0.784 | 144 |
| Store Item · store × item | store_item 2 / 22 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.688 | 2.239 | Prophet (0.688) | 0.646 | 76 |
| Store Item · store × item | store_item 2 / 24 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.877 | 2.227 | MSTL (0.747) | 0.629 | 153 |
| Store Item · store × item | store_item 2 / 27 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.617 | 1.315 | Prophet (0.617) | 0.758 | 65 |
| Store Item · store × item | store_item 2 / 29 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.777 | 2.376 | Prophet (0.777) | 0.832 | 70 |
| Store Item · store × item | store_item 2 / 31 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.841 | 2.857 | Prophet (0.841) | 0.811 | 120 |
| Store Item · store × item | store_item 2 / 34 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.802 | 2.072 | Prophet (0.856) | 0.770 | 66 |
| Store Item · store × item | store_item 2 / 35 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.167 | 2.689 | Prophet (0.897) | 0.775 | 75 |
| Store Item · store × item | store_item 2 / 38 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.754 | 2.734 | MSTL (0.837) | 0.738 | 81 |
| Store Item · store × item | store_item 2 / 39 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.902 | 1.833 | Prophet (0.745) | 0.634 | 95 |
| Store Item · store × item | store_item 2 / 42 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.204 | 1.882 | Prophet (0.671) | 0.586 | 81 |
| Store Item · store × item | store_item 3 / 1 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.030 | 1.029 | Prophet (0.652) | 0.630 | 186 |
| Store Item · store × item | store_item 3 / 3 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.348 | 1.573 | Prophet (1.042) | 0.856 | 77 |
| Store Item · store × item | store_item 3 / 5 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.049 | 1.157 | SARIMAX (0.679) | 0.690 | 95 |
| Store Item · store × item | store_item 3 / 7 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.661 | 2.336 | Prophet (0.661) | 0.750 | 108 |
| Store Item · store × item | store_item 3 / 8 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 1.034 | 3.140 | MSTL (0.901) | 0.722 | 93 |
| Store Item · store × item | store_item 3 / 9 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.594 | 1.677 | Prophet (0.594) | 0.755 | 150 |
| Store Item · store × item | store_item 3 / 11 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.982 | 2.205 | MSTL (0.962) | 0.713 | 107 |
| Store Item · store × item | store_item 3 / 13 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 2.149 | 2.328 | Prophet (0.594) | 0.784 | 67 |
| Store Item · store × item | store_item 3 / 15 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Seasonal naive | 2.885 | 2.885 | Prophet (0.714) | 0.889 | 122 |
| Store Item · store × item | store_item 3 / 19 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.632 | 2.197 | Prophet (0.741) | 0.849 | 98 |
| Store Item · store × item | store_item 3 / 20 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.814 | 1.843 | Prophet (0.814) | 0.778 | 174 |
| Store Item · store × item | store_item 3 / 21 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.902 | 2.076 | Prophet (0.729) | 0.730 | 70 |
| Store Item · store × item | store_item 3 / 23 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.265 | 1.861 | Prophet (0.926) | 0.694 | 88 |
| Store Item · store × item | store_item 3 / 24 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 2.053 | 2.325 | Prophet (0.985) | 0.989 | 178 |
| Store Item · store × item | store_item 3 / 27 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.575 | 1.858 | Prophet (0.575) | 0.841 | 103 |
| Store Item · store × item | store_item 3 / 28 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 1.093 | 2.873 | Prophet (1.093) | 0.754 | 75 |
| Store Item · store × item | store_item 3 / 30 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 1.782 | 1.999 | Prophet (0.801) | 0.749 | 100 |
| Store Item · store × item | store_item 3 / 33 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.842 | 2.295 | Prophet (0.667) | 0.781 | 115 |
| Store Item · store × item | store_item 3 / 35 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.644 | 2.492 | Prophet (0.644) | 0.667 | 97 |
| Store Item · store × item | store_item 3 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.439 | 1.883 | Prophet (0.708) | 0.767 | 78 |
| Store Item · store × item | store_item 3 / 38 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.657 | 2.667 | Prophet (0.732) | 0.802 | 76 |
| Store Item · store × item | store_item 3 / 41 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.628 | 1.684 | Prophet (0.628) | 0.713 | 121 |
| Store Item · store × item | store_item 3 / 44 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.913 | 2.267 | Prophet (0.659) | 0.803 | 94 |
| Store Item · store × item | store_item 3 / 45 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.998 | 2.539 | MSTL (0.793) | 0.864 | 80 |
| Store Item · store × item | store_item 3 / 48 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.281 | 1.780 | Prophet (0.706) | 0.731 | 182 |
| Store Item · store × item | store_item 3 / 50 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.283 | 2.303 | Prophet (0.723) | 0.775 | 69 |
| Store Item · store × item | store_item 4 / 4 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.937 | 1.091 | SARIMAX (0.837) | 0.824 | 83 |
| Store Item · store × item | store_item 4 / 6 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 1.619 | 2.116 | Prophet (0.506) | 0.903 | 132 |
| Store Item · store × item | store_item 4 / 8 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.704 | 2.057 | Prophet (0.704) | 0.747 | 78 |
| Store Item · store × item | store_item 4 / 18 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 2.334 | 2.473 | Prophet (0.875) | 0.896 | 74 |
| Store Item · store × item | store_item 4 / 21 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.765 | 2.198 | Prophet (0.888) | 0.732 | 64 |
| Store Item · store × item | store_item 4 / 22 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.835 | 1.772 | Prophet (0.735) | 0.739 | 171 |
| Store Item · store × item | store_item 4 / 24 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.674 | 2.429 | Prophet (0.674) | 0.789 | 106 |
| Store Item · store × item | store_item 4 / 27 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.242 | 1.335 | Prophet (0.710) | 0.812 | 69 |
| Store Item · store × item | store_item 4 / 33 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.280 | 2.319 | Prophet (0.781) | 0.748 | 75 |
| Store Item · store × item | store_item 4 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.289 | 2.282 | Prophet (0.724) | 0.719 | 96 |
| Store Item · store × item | store_item 4 / 37 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.885 | 1.443 | Prophet (0.645) | 0.738 | 94 |
| Store Item · store × item | store_item 4 / 38 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.914 | 2.397 | Prophet (0.914) | 0.667 | 116 |
| Store Item · store × item | store_item 4 / 42 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.850 | 1.747 | Prophet (0.850) | 0.739 | 72 |
| Store Item · store × item | store_item 4 / 44 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.717 | 1.890 | Prophet (0.778) | 0.818 | 121 |
| Store Item · store × item | store_item 4 / 45 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.974 | 1.960 | Prophet (0.974) | 0.773 | 93 |
| Store Item · store × item | store_item 4 / 46 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.361 | 1.991 | Prophet (0.657) | 0.716 | 75 |
| Store Item · store × item | store_item 4 / 48 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.795 | 2.602 | Prophet (0.795) | 0.744 | 187 |
| Store Item · store × item | store_item 4 / 49 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.663 | 1.600 | Prophet (0.663) | 0.716 | 111 |
| Store Item · store × item | store_item 4 / 50 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.828 | 2.688 | Prophet (0.828) | 0.921 | 80 |
| Store Item · store × item | store_item 5 / 3 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.589 | 1.745 | Prophet (0.589) | 0.873 | 66 |
| Store Item · store × item | store_item 5 / 7 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.762 | 2.089 | MSTL (0.638) | 0.874 | 74 |
| Store Item · store × item | store_item 5 / 8 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.792 | 2.110 | Prophet (0.792) | 0.815 | 116 |
| Store Item · store × item | store_item 5 / 9 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.657 | 2.224 | Prophet (0.856) | 0.875 | 99 |
| Store Item · store × item | store_item 5 / 13 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.977 | 2.545 | Prophet (0.977) | 0.900 | 180 |
| Store Item · store × item | store_item 5 / 14 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.709 | 2.067 | Prophet (0.709) | 0.758 | 64 |
| Store Item · store × item | store_item 5 / 16 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.022 | 1.720 | Prophet (0.771) | 0.710 | 61 |
| Store Item · store × item | store_item 5 / 18 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.557 | 1.854 | Prophet (0.610) | 0.783 | 170 |
| Store Item · store × item | store_item 5 / 20 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.147 | 1.479 | Prophet (0.805) | 0.876 | 121 |
| Store Item · store × item | store_item 5 / 21 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.756 | 1.682 | Prophet (0.756) | 0.695 | 67 |
| Store Item · store × item | store_item 5 / 24 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.835 | 1.862 | MSTL (0.802) | 0.943 | 83 |
| Store Item · store × item | store_item 5 / 25 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.843 | 2.767 | MSTL (0.762) | 0.854 | 77 |
| Store Item · store × item | store_item 5 / 27 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.623 | 1.443 | Prophet (0.623) | 0.890 | 100 |
| Store Item · store × item | store_item 5 / 28 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.702 | 2.445 | Prophet (0.702) | 0.829 | 103 |
| Store Item · store × item | store_item 5 / 29 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.274 | 1.615 | Prophet (0.848) | 0.770 | 80 |
| Store Item · store × item | store_item 5 / 33 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.350 | 2.413 | MSTL (0.714) | 0.581 | 95 |
| Store Item · store × item | store_item 5 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.987 | 1.952 | Prophet (0.634) | 0.786 | 92 |
| Store Item · store × item | store_item 5 / 39 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.025 | 2.609 | Prophet (0.712) | 0.855 | 73 |
| Store Item · store × item | store_item 5 / 45 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.734 | 1.866 | Prophet (0.734) | 0.754 | 160 |
| Store Item · store × item | store_item 5 / 50 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.899 | 1.546 | Prophet (0.899) | 0.745 | 117 |
| Store Item · store × item | store_item 6 / 1 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.754 | 1.363 | Prophet (0.754) | 0.733 | 162 |
| Store Item · store × item | store_item 6 / 3 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.821 | 1.480 | Ensemble (top 3) (0.817) | 0.895 | 100 |
| Store Item · store × item | store_item 6 / 4 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.750 | 1.585 | Prophet (0.750) | 0.909 | 70 |
| Store Item · store × item | store_item 6 / 10 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 2.387 | 2.550 | Prophet (0.631) | 0.608 | 66 |
| Store Item · store × item | store_item 6 / 13 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 2.070 | 2.013 | Prophet (0.861) | 0.954 | 65 |
| Store Item · store × item | store_item 6 / 15 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.890 | 1.817 | MSTL (0.693) | 0.806 | 196 |
| Store Item · store × item | store_item 6 / 19 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.585 | 0.995 | SARIMAX (0.521) | 0.843 | 104 |
| Store Item · store × item | store_item 6 / 23 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.624 | 1.439 | SARIMAX (0.612) | 0.883 | 69 |
| Store Item · store × item | store_item 6 / 25 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.904 | 2.335 | Prophet (0.904) | 0.730 | 75 |
| Store Item · store × item | store_item 6 / 27 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.056 | 1.334 | Prophet (0.642) | 0.714 | 82 |
| Store Item · store × item | store_item 6 / 29 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.736 | 1.693 | Prophet (0.736) | 0.739 | 103 |
| Store Item · store × item | store_item 6 / 31 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.751 | 1.782 | Prophet (0.751) | 0.696 | 81 |
| Store Item · store × item | store_item 6 / 34 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 1.486 | 1.681 | Prophet (0.662) | 0.652 | 68 |
| Store Item · store × item | store_item 6 / 37 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.669 | 1.163 | Prophet (0.669) | 0.634 | 100 |
| Store Item · store × item | store_item 6 / 39 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.711 | 2.033 | Prophet (0.671) | 0.630 | 90 |
| Store Item · store × item | store_item 6 / 41 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.186 | 0.962 | Prophet (0.624) | 0.648 | 155 |
| Store Item · store × item | store_item 6 / 43 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.791 | 2.062 | Prophet (0.791) | 0.766 | 94 |
| Store Item · store × item | store_item 6 / 45 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.767 | 1.778 | Prophet (0.767) | 0.836 | 79 |
| Store Item · store × item | store_item 6 / 48 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.762 | 1.869 | Prophet (0.812) | 0.732 | 113 |
| Store Item · store × item | store_item 6 / 50 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.842 | 2.466 | MSTL (0.811) | 0.779 | 99 |
| Store Item · store × item | store_item 7 / 2 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.980 | 1.697 | Prophet (0.980) | 0.761 | 104 |
| Store Item · store × item | store_item 7 / 8 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.681 | 2.462 | Prophet (0.681) | 0.825 | 74 |
| Store Item · store × item | store_item 7 / 9 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.810 | 1.955 | MSTL (0.603) | 0.635 | 171 |
| Store Item · store × item | store_item 7 / 11 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.010 | 2.377 | Prophet (0.830) | 0.820 | 137 |
| Store Item · store × item | store_item 7 / 13 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.448 | 1.620 | Prophet (0.643) | 0.828 | 64 |
| Store Item · store × item | store_item 7 / 17 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.844 | 1.782 | Prophet (0.844) | 0.834 | 68 |
| Store Item · store × item | store_item 7 / 19 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.832 | 2.007 | Prophet (0.476) | 0.846 | 144 |
| Store Item · store × item | store_item 7 / 20 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.768 | 2.178 | Prophet (0.768) | 0.683 | 67 |
| Store Item · store × item | store_item 7 / 21 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.578 | 2.047 | Prophet (0.578) | 0.778 | 83 |
| Store Item · store × item | store_item 7 / 22 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.700 | 1.881 | Prophet (0.926) | 0.957 | 84 |
| Store Item · store × item | store_item 7 / 23 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.724 | 1.917 | Prophet (0.724) | 0.826 | 100 |
| Store Item · store × item | store_item 7 / 26 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.462 | 1.446 | Prophet (0.588) | 0.676 | 114 |
| Store Item · store × item | store_item 7 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.539 | 1.979 | Prophet (0.539) | 0.840 | 82 |
| Store Item · store × item | store_item 7 / 37 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.731 | 1.421 | Prophet (0.731) | 0.758 | 66 |
| Store Item · store × item | store_item 7 / 41 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.872 | 1.690 | Prophet (0.872) | 0.782 | 97 |
| Store Item · store × item | store_item 7 / 43 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 1.482 | 1.975 | Prophet (0.844) | 0.817 | 90 |
| Store Item · store × item | store_item 8 / 1 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.675 | 1.343 | Prophet (0.675) | 0.676 | 99 |
| Store Item · store × item | store_item 8 / 4 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.175 | 1.463 | Prophet (0.625) | 0.647 | 99 |
| Store Item · store × item | store_item 8 / 6 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.615 | 3.180 | Prophet (0.615) | 0.933 | 80 |
| Store Item · store × item | store_item 8 / 9 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.767 | 2.443 | Prophet (0.767) | 0.848 | 128 |
| Store Item · store × item | store_item 8 / 11 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.512 | 2.461 | Prophet (0.832) | 0.761 | 64 |
| Store Item · store × item | store_item 8 / 14 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.829 | 2.113 | Prophet (0.829) | 0.812 | 104 |
| Store Item · store × item | store_item 8 / 16 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.589 | 2.152 | Prophet (0.589) | 0.853 | 97 |
| Store Item · store × item | store_item 8 / 18 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.763 | 2.716 | Prophet (0.763) | 0.806 | 159 |
| Store Item · store × item | store_item 8 / 22 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.882 | 2.883 | Prophet (0.882) | 0.770 | 65 |
| Store Item · store × item | store_item 8 / 23 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.833 | 1.869 | Prophet (0.833) | 0.895 | 78 |
| Store Item · store × item | store_item 8 / 24 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.583 | 2.008 | Prophet (0.751) | 0.694 | 150 |
| Store Item · store × item | store_item 8 / 25 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.940 | 2.991 | MSTL (0.729) | 0.778 | 104 |
| Store Item · store × item | store_item 8 / 27 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.000 | 1.154 | Prophet (0.713) | 0.666 | 80 |
| Store Item · store × item | store_item 8 / 28 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.934 | 3.025 | Prophet (0.934) | 0.791 | 85 |
| Store Item · store × item | store_item 8 / 32 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.705 | 1.837 | Prophet (0.705) | 0.781 | 72 |
| Store Item · store × item | store_item 8 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.955 | 2.759 | MSTL (0.738) | 0.937 | 98 |
| Store Item · store × item | store_item 8 / 38 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.814 | 2.401 | Prophet (0.814) | 0.793 | 91 |
| Store Item · store × item | store_item 8 / 41 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.334 | 2.175 | Prophet (0.694) | 0.873 | 80 |
| Store Item · store × item | store_item 8 / 44 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.770 | 2.006 | Prophet (0.690) | 0.703 | 96 |
| Store Item · store × item | store_item 8 / 45 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.710 | 2.210 | Prophet (0.710) | 0.754 | 82 |
| Store Item · store × item | store_item 8 / 46 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.714 | 2.189 | Prophet (0.714) | 0.747 | 77 |
| Store Item · store × item | store_item 8 / 47 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.708 | 1.590 | Prophet (0.708) | 0.706 | 151 |
| Store Item · store × item | store_item 8 / 50 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.837 | 2.571 | MSTL (0.672) | 0.730 | 92 |
| Store Item · store × item | store_item 9 / 2 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.386 | 2.068 | Prophet (0.639) | 0.681 | 147 |
| Store Item · store × item | store_item 9 / 3 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.614 | 1.637 | Prophet (0.722) | 0.659 | 92 |
| Store Item · store × item | store_item 9 / 6 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.768 | 1.824 | Prophet (0.768) | 0.647 | 93 |
| Store Item · store × item | store_item 9 / 7 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.263 | 1.583 | Prophet (0.569) | 0.827 | 146 |
| Store Item · store × item | store_item 9 / 10 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.756 | 2.203 | Prophet (0.732) | 0.842 | 79 |
| Store Item · store × item | store_item 9 / 11 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.162 | 2.370 | Prophet (0.486) | 0.735 | 146 |
| Store Item · store × item | store_item 9 / 12 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.834 | 1.521 | MSTL (0.674) | 0.837 | 71 |
| Store Item · store × item | store_item 9 / 18 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 1.075 | 2.296 | MSTL (0.893) | 0.829 | 76 |
| Store Item · store × item | store_item 9 / 20 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.944 | 1.898 | Prophet (0.673) | 0.780 | 114 |
| Store Item · store × item | store_item 9 / 23 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.265 | 1.849 | Prophet (0.778) | 0.871 | 68 |
| Store Item · store × item | store_item 9 / 31 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.728 | 1.871 | Prophet (0.728) | 0.887 | 79 |
| Store Item · store × item | store_item 9 / 32 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.688 | 2.054 | Prophet (0.688) | 0.727 | 104 |
| Store Item · store × item | store_item 9 / 33 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.224 | 2.441 | MSTL (0.772) | 0.897 | 123 |
| Store Item · store × item | store_item 9 / 36 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.701 | 2.745 | Prophet (0.701) | 0.874 | 82 |
| Store Item · store × item | store_item 9 / 37 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.676 | 2.166 | Prophet (0.805) | 0.939 | 76 |
| Store Item · store × item | store_item 9 / 39 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.739 | 2.049 | Prophet (0.739) | 0.849 | 110 |
| Store Item · store × item | store_item 9 / 40 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.229 | 1.913 | Prophet (0.753) | 0.827 | 96 |
| Store Item · store × item | store_item 9 / 42 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.384 | 2.059 | Prophet (0.866) | 0.856 | 77 |
| Store Item · store × item | store_item 9 / 43 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.263 | 1.660 | Prophet (0.725) | 0.775 | 154 |
| Store Item · store × item | store_item 9 / 46 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.768 | 1.756 | Prophet (0.768) | 0.690 | 93 |
| Store Item · store × item | store_item 9 / 47 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.219 | 1.257 | Prophet (0.656) | 0.783 | 73 |
| Store Item · store × item | store_item 9 / 49 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Theta | 1.752 | 1.894 | Prophet (0.679) | 0.723 | 131 |
| Store Item · store × item | store_item 10 / 2 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.825 | 2.565 | Prophet (0.825) | 0.743 | 181 |
| Store Item · store × item | store_item 10 / 5 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 0.949 | 1.023 | Prophet (0.674) | 0.870 | 82 |
| Store Item · store × item | store_item 10 / 14 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Holt-Winters | 1.888 | 2.026 | MSTL (0.737) | 0.741 | 100 |
| Store Item · store × item | store_item 10 / 15 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.733 | 2.870 | MSTL (0.728) | 0.823 | 146 |
| Store Item · store × item | store_item 10 / 16 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.269 | 2.015 | MSTL (0.803) | 0.784 | 62 |
| Store Item · store × item | store_item 10 / 17 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.272 | 1.417 | Prophet (0.719) | 0.621 | 83 |
| Store Item · store × item | store_item 10 / 20 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | AutoETS | 1.851 | 1.704 | MSTL (0.763) | 0.785 | 106 |
| Store Item · store × item | store_item 10 / 26 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 1.002 | 2.125 | MSTL (0.959) | 0.767 | 86 |
| Store Item · store × item | store_item 10 / 28 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.721 | 2.319 | Prophet (0.721) | 0.717 | 79 |
| Store Item · store × item | store_item 10 / 30 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.562 | 1.711 | Prophet (0.562) | 0.799 | 94 |
| Store Item · store × item | store_item 10 / 32 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 2.017 | 2.322 | Prophet (0.657) | 0.675 | 118 |
| Store Item · store × item | store_item 10 / 34 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | SARIMA | 1.291 | 1.695 | Prophet (0.609) | 0.570 | 93 |
| Store Item · store × item | store_item 10 / 35 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.765 | 1.894 | Prophet (0.765) | 0.720 | 88 |
| Store Item · store × item | store_item 10 / 37 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.582 | 1.363 | Prophet (0.582) | 0.737 | 72 |
| Store Item · store × item | store_item 10 / 41 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.440 | 1.344 | Prophet (0.440) | 0.703 | 102 |
| Store Item · store × item | store_item 10 / 49 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Ensemble (top 3) | 1.181 | 1.374 | Prophet (0.710) | 0.679 | 81 |
| Store Item · store × item | store_item 10 / 50 | 1,826 | 1826 | 2017-12-02 – 2017-12-31 | Prophet | 0.735 | 1.715 | Prophet (0.735) | 0.728 | 141 |

## Caveats

- One held-out window per series (the most recent 30 days or 13 weeks). A different window could rank models differently; the paper's M5 study uses many more series for statistical tests.
- Walmart's 45 stores and Avocado's 54 regions overlap in what they measure (Avocado regions include states, multi-state regions and TotalUS), so series are not independent.
- **Where it ran.** DMart, Walmart and Avocado ran on a 12-core Mac. The Kaggle series ran on GitHub Actions (`.github/workflows/kaggle-benchmark.yml`): 20 Linux machines with 4 cores each, every machine running the same code on the full files and taking every 20th series (`--shard i/20`). Times per series are therefore not comparable between the two groups.
- **Store Item totals.** Their MASE is above 1 even though they beat the seasonal-naive model by a wide margin (median 1.59 vs 7.13). MASE divides by the in-sample *weekly* naive error, which is small for these very smooth series, while the 30-day test window also carries the yearly swing that a weekly naive forecast cannot follow.
- The Kaggle random series are a sample (seed 42): 200 of 1,115 Rossmann stores, 200 of 1,782 Favorita store × family series and 200 of 500 Store Item store × item series.
- Store Item Demand is widely believed to be synthetic (very regular trend and weekly pattern), so it tests the pipeline more than real-world messiness.
- DMart was totalled per day by the benchmark (see *What was run*); on the committed code the app does not do this yet.
