# DemandSense v0.1 vs v0.2 on six full retail datasets

Generated 2026-12-06T18:52:11Z by `backend/benchmarks/version_comparison_report.py`. Do not edit by hand.

## What was compared

- **v0.1** is commit `5675f1c`, the last commit before the v0.2 rewrite. It trains 19 models (statistical, machine-learning and 7 deep-learning models: RNN, LSTM, GRU, BiLSTM, CNN1D, TCN, Transformer) in threads and picks the one with the lowest RMSE on its *own* internal validation. Deep-learning models run only when there is enough history (500 daily or 104 weekly points).
- **v0.2** is the current code: 15 models plus a top-3 ensemble, all ranked on one common backtest by MASE.
- **Same test for both.** Every series from the full-dataset benchmark (DMart, Walmart, Avocado and the Kaggle datasets Rossmann, Favorita and Store Item), the same held-out window (last 30 days or 13 weeks), and the same scoring code. Each version uses its own data preparation, models and model selection.
- **Where it ran.** v0.1 ran on GitHub Actions (`.github/workflows/benchmark-v01.yml` and `benchmark-v01-dmart.yml`), each series in a fresh process. v0.2's results are those in [`../full_datasets/`](../full_datasets/results.md).

## Headline

- **780 series** compared.
- v0.2 was more accurate on **545 of 780** series (70%); v0.1 on 194, tied on 41. Wilcoxon signed-rank p < 0.001.
- Median held-out MASE: **v0.2 0.758** vs v0.1 1.136 (seasonal naive 1.024). Geometric mean: v0.2 0.844 vs v0.1 1.160, an improvement of 27%.
- Beats seasonal naive: v0.2 on 622 of 780, v0.1 on 415 of 780.
- v0.1 trained its deep-learning models on 780 of 780 series and selected one on 78.

![v0.1 vs v0.2 by dataset](images/fig1_v01_vs_v02_by_dataset.png)

## By dataset

| Dataset | Series | Median MASE v0.1 | Median MASE v0.2 | Seasonal naive | v0.2 better on | v0.1 beats naive | v0.2 beats naive | Wilcoxon p |
|---|---|---|---|---|---|---|---|---|
| DMart · quantity | 6 | 0.727 | 0.729 | 1.130 | 3 of 6 | 6 of 6 | 6 of 6 | 1.000 |
| DMart · revenue | 6 | 0.766 | 0.766 | 1.216 | 2 of 6 | 6 of 6 | 6 of 6 | 0.438 |
| Walmart · weekly sales | 46 | 0.660 | 0.527 | 0.725 | 41 of 46 | 27 of 46 | 40 of 46 | < 0.001 |
| Avocado · volume | 54 | 1.824 | 1.448 | 1.178 | 35 of 54 | 7 of 54 | 12 of 54 | 0.002 |
| Avocado · average price | 1 | 0.432 | 0.494 | 0.727 | 0 of 1 | 1 of 1 | 1 of 1 | — |
| Rossmann · total + stores | 201 | 1.180 | 0.500 | 0.777 | 173 of 201 | 43 of 201 | 184 of 201 | < 0.001 |
| Favorita · total + stores | 55 | 1.008 | 0.767 | 0.839 | 43 of 55 | 15 of 55 | 35 of 55 | < 0.001 |
| Favorita · store × family | 200 | 1.032 | 0.880 | 1.020 | 121 of 200 | 105 of 200 | 139 of 200 | < 0.001 |
| Store Item · total + stores | 11 | 3.368 | 1.586 | 7.129 | 10 of 11 | 11 of 11 | 11 of 11 | 0.002 |
| Store Item · store × item | 200 | 1.196 | 0.962 | 2.007 | 117 of 200 | 194 of 200 | 188 of 200 | < 0.001 |

![v0.1 vs v0.2, per series](images/fig2_paired_series.png)

## v0.1's models

| Model | Median held-out MASE | Chosen by v0.1 on | Series trained |
|---|---|---|---|
| Prophet | 0.758 | 27 | 780 |
| SARIMA | 0.784 | 141 | 660 |
| SARIMAX | 0.824 | 169 | 636 |
| Holt-Winters | 0.953 | 2 | 780 |
| XGBoost | 1.168 | 182 | 780 |
| Random forest | 1.175 | 80 | 780 |
| ARIMA | 1.204 | 20 | 745 |
| RNN (deep learning) | 1.212 | 7 | 780 |
| Moving average | 1.226 | 27 | 780 |
| TCN (deep learning) | 1.228 | 23 | 736 |
| SVM | 1.238 | 2 | 780 |
| Croston (SBA) | 1.241 | 0 | 780 |
| BiLSTM (deep learning) | 1.247 | 6 | 751 |
| Transformer (deep learning) | 1.259 | 14 | 659 |
| GRU (deep learning) | 1.264 | 7 | 773 |
| LSTM (deep learning) | 1.269 | 5 | 780 |
| Exp. smoothing | 1.276 | 2 | 780 |
| CNN1D (deep learning) | 1.305 | 16 | 780 |
| KNN | 1.334 | 50 | 780 |

![v0.1 model leaderboard](images/fig3_v01_model_leaderboard.png)

## Every series

| Dataset | Series | v0.1 selected | v0.1 MASE | v0.2 selected | v0.2 MASE | Seasonal naive |
|---|---|---|---|---|---|---|
| DMart · quantity | All rows (total) | XGBoost | 0.906 | XGBoost | 0.910 | 1.259 |
| DMart · quantity | ProductCategory Beauty & Personal Care | XGBoost | 0.680 | Holt-Winters | 0.670 | 0.917 |
| DMart · quantity | ProductCategory Clothing | XGBoost | 0.717 | Prophet | 0.704 | 1.271 |
| DMart · quantity | ProductCategory Electronics | Exp. smoothing | 0.655 | Theta | 0.665 | 0.855 |
| DMart · quantity | ProductCategory Grocery | XGBoost | 0.944 | Theta | 0.939 | 1.424 |
| DMart · quantity | ProductCategory Home & Kitchen | XGBoost | 0.737 | XGBoost | 0.753 | 1.001 |
| DMart · revenue | All rows (total) | XGBoost | 0.831 | Holt-Winters | 0.872 | 1.239 |
| DMart · revenue | ProductCategory Beauty & Personal Care | XGBoost | 0.715 | AutoETS | 0.723 | 1.134 |
| DMart · revenue | ProductCategory Clothing | XGBoost | 0.746 | Ensemble (top 3) | 0.747 | 1.308 |
| DMart · revenue | ProductCategory Electronics | LSTM | 0.636 | Theta | 0.682 | 0.990 |
| DMart · revenue | ProductCategory Grocery | XGBoost | 1.016 | AutoETS | 1.000 | 1.517 |
| DMart · revenue | ProductCategory Home & Kitchen | XGBoost | 0.787 | ARIMA | 0.785 | 1.193 |
| Walmart · weekly sales | All rows (total) | CNN1D | 0.893 | Ensemble (top 3) | 0.424 | 0.621 |
| Walmart · weekly sales | Store 1 | SARIMA | 0.581 | AutoETS | 0.534 | 0.722 |
| Walmart · weekly sales | Store 2 | CNN1D | 0.661 | AutoETS | 0.574 | 1.220 |
| Walmart · weekly sales | Store 3 | CNN1D | 0.634 | Ensemble (top 3) | 0.500 | 1.055 |
| Walmart · weekly sales | Store 4 | SARIMA | 0.582 | Theta | 0.309 | 0.373 |
| Walmart · weekly sales | Store 5 | TCN | 0.810 | Ensemble (top 3) | 0.530 | 0.930 |
| Walmart · weekly sales | Store 6 | SARIMA | 0.736 | Theta | 0.595 | 0.857 |
| Walmart · weekly sales | Store 7 | SARIMA | 0.723 | Ensemble (top 3) | 0.825 | 0.310 |
| Walmart · weekly sales | Store 8 | TCN | 0.897 | Ensemble (top 3) | 0.822 | 1.228 |
| Walmart · weekly sales | Store 9 | SARIMA | 0.652 | Theta | 0.543 | 0.641 |
| Walmart · weekly sales | Store 10 | Transformer | 1.348 | Prophet | 0.511 | 0.543 |
| Walmart · weekly sales | Store 11 | CNN1D | 1.040 | Ensemble (top 3) | 0.662 | 0.907 |
| Walmart · weekly sales | Store 12 | TCN | 1.249 | AutoETS | 0.501 | 0.537 |
| Walmart · weekly sales | Store 13 | CNN1D | 0.548 | Theta | 0.541 | 0.744 |
| Walmart · weekly sales | Store 14 | Random forest | 1.071 | Ensemble (top 3) | 0.312 | 2.022 |
| Walmart · weekly sales | Store 15 | SARIMA | 0.659 | Prophet | 0.402 | 0.517 |
| Walmart · weekly sales | Store 16 | SARIMA | 0.545 | Ensemble (top 3) | 0.524 | 0.702 |
| Walmart · weekly sales | Store 17 | SARIMA | 0.642 | Theta | 0.478 | 0.830 |
| Walmart · weekly sales | Store 18 | SARIMA | 0.901 | Theta | 0.836 | 1.274 |
| Walmart · weekly sales | Store 19 | SARIMA | 0.660 | Ensemble (top 3) | 0.567 | 0.630 |
| Walmart · weekly sales | Store 20 | Random forest | 0.794 | Ensemble (top 3) | 0.524 | 0.834 |
| Walmart · weekly sales | Store 21 | Transformer | 1.388 | Ensemble (top 3) | 0.523 | 1.036 |
| Walmart · weekly sales | Store 22 | SARIMA | 0.593 | Ensemble (top 3) | 0.529 | 0.704 |
| Walmart · weekly sales | Store 23 | RNN | 0.974 | Prophet | 0.545 | 0.597 |
| Walmart · weekly sales | Store 24 | SARIMA | 0.645 | Ensemble (top 3) | 0.560 | 0.697 |
| Walmart · weekly sales | Store 25 | TCN | 0.639 | Prophet | 0.419 | 0.816 |
| Walmart · weekly sales | Store 26 | SARIMA | 0.551 | Ensemble (top 3) | 0.540 | 0.635 |
| Walmart · weekly sales | Store 27 | SARIMA | 0.649 | Ensemble (top 3) | 0.333 | 0.728 |
| Walmart · weekly sales | Store 28 | SARIMA | 1.157 | Ensemble (top 3) | 1.021 | 1.024 |
| Walmart · weekly sales | Store 29 | SARIMA | 1.056 | Prophet | 0.979 | 0.923 |
| Walmart · weekly sales | Store 30 | RNN | 0.274 | Ensemble (top 3) | 0.376 | 1.409 |
| Walmart · weekly sales | Store 31 | CNN1D | 0.478 | Seasonal naive | 0.558 | 0.558 |
| Walmart · weekly sales | Store 32 | CNN1D | 0.858 | Ensemble (top 3) | 0.613 | 0.767 |
| Walmart · weekly sales | Store 33 | ARIMA | 0.284 | ARIMA | 0.284 | 0.680 |
| Walmart · weekly sales | Store 34 | CNN1D | 0.632 | Ensemble (top 3) | 0.381 | 0.910 |
| Walmart · weekly sales | Store 35 | SARIMA | 0.364 | Ensemble (top 3) | 0.598 | 0.394 |
| Walmart · weekly sales | Store 36 | TCN | 0.262 | ARIMA | 0.099 | 0.721 |
| Walmart · weekly sales | Store 37 | XGBoost | 0.863 | Ensemble (top 3) | 0.707 | 0.763 |
| Walmart · weekly sales | Store 38 | SARIMA | 0.721 | Ensemble (top 3) | 0.501 | 0.697 |
| Walmart · weekly sales | Store 39 | Transformer | 0.645 | Ensemble (top 3) | 0.335 | 1.039 |
| Walmart · weekly sales | Store 40 | SARIMA | 0.538 | Ensemble (top 3) | 0.491 | 0.598 |
| Walmart · weekly sales | Store 41 | TCN | 0.818 | Prophet | 0.327 | 1.186 |
| Walmart · weekly sales | Store 42 | SARIMA | 1.174 | Ensemble (top 3) | 0.901 | 0.553 |
| Walmart · weekly sales | Store 43 | BiLSTM | 0.538 | Ensemble (top 3) | 0.242 | 0.494 |
| Walmart · weekly sales | Store 44 | SARIMA | 0.482 | Ensemble (top 3) | 0.381 | 1.628 |
| Walmart · weekly sales | Store 45 | CNN1D | 1.186 | Ensemble (top 3) | 0.824 | 0.637 |
| Avocado · volume | region Albany | CNN1D | 1.434 | Moving average | 1.355 | 0.754 |
| Avocado · volume | region Atlanta | TCN | 1.806 | Ensemble (top 3) | 1.955 | 1.130 |
| Avocado · volume | region BaltimoreWashington | Transformer | 2.912 | Ensemble (top 3) | 2.867 | 1.905 |
| Avocado · volume | region Boise | Transformer | 1.177 | Ensemble (top 3) | 0.836 | 0.825 |
| Avocado · volume | region Boston | CNN1D | 1.782 | Holt-Winters | 1.042 | 1.024 |
| Avocado · volume | region BuffaloRochester | ARIMA | 1.355 | Croston (SBA) | 1.573 | 0.729 |
| Avocado · volume | region California | TCN | 2.033 | Ensemble (top 3) | 1.279 | 0.903 |
| Avocado · volume | region Charlotte | TCN | 3.279 | Moving average | 3.689 | 2.730 |
| Avocado · volume | region Chicago | SARIMAX | 1.006 | Prophet | 1.660 | 1.204 |
| Avocado · volume | region CincinnatiDayton | Moving average | 1.997 | Seasonal naive | 0.792 | 0.792 |
| Avocado · volume | region Columbus | TCN | 1.934 | Seasonal naive | 0.994 | 0.994 |
| Avocado · volume | region DallasFtWorth | KNN | 1.880 | Ensemble (top 3) | 1.906 | 1.493 |
| Avocado · volume | region Denver | KNN | 1.006 | Ensemble (top 3) | 0.735 | 0.931 |
| Avocado · volume | region Detroit | BiLSTM | 2.087 | Seasonal naive | 1.105 | 1.105 |
| Avocado · volume | region GrandRapids | Transformer | 1.839 | Seasonal naive | 0.779 | 0.779 |
| Avocado · volume | region GreatLakes | SARIMAX | 0.981 | SARIMA | 1.022 | 1.016 |
| Avocado · volume | region HarrisburgScranton | GRU | 2.578 | AutoETS | 2.456 | 1.440 |
| Avocado · volume | region HartfordSpringfield | GRU | 2.103 | Croston (SBA) | 2.089 | 1.281 |
| Avocado · volume | region Houston | Transformer | 2.359 | ARIMA | 2.810 | 1.836 |
| Avocado · volume | region Indianapolis | Transformer | 3.039 | MSTL | 0.931 | 1.488 |
| Avocado · volume | region Jacksonville | TCN | 1.395 | Croston (SBA) | 1.467 | 0.876 |
| Avocado · volume | region LasVegas | ARIMA | 1.600 | Ensemble (top 3) | 0.950 | 0.943 |
| Avocado · volume | region LosAngeles | TCN | 1.086 | Ensemble (top 3) | 0.764 | 1.082 |
| Avocado · volume | region Louisville | KNN | 1.460 | Ensemble (top 3) | 0.977 | 1.171 |
| Avocado · volume | region MiamiFtLauderdale | TCN | 1.464 | Ensemble (top 3) | 1.360 | 1.023 |
| Avocado · volume | region Midsouth | GRU | 3.634 | Croston (SBA) | 4.304 | 1.958 |
| Avocado · volume | region Nashville | TCN | 1.920 | Ensemble (top 3) | 1.009 | 0.861 |
| Avocado · volume | region NewOrleansMobile | LSTM | 1.809 | ARIMA | 1.548 | 1.271 |
| Avocado · volume | region NewYork | Transformer | 2.006 | Croston (SBA) | 2.151 | 1.528 |
| Avocado · volume | region Northeast | GRU | 2.192 | Ensemble (top 3) | 1.993 | 1.352 |
| Avocado · volume | region NorthernNewEngland | XGBoost | 1.507 | Ensemble (top 3) | 1.459 | 1.185 |
| Avocado · volume | region Orlando | RNN | 1.646 | Croston (SBA) | 1.780 | 1.207 |
| Avocado · volume | region Philadelphia | BiLSTM | 1.861 | Ensemble (top 3) | 1.932 | 1.255 |
| Avocado · volume | region PhoenixTucson | Transformer | 1.862 | Ensemble (top 3) | 0.868 | 0.968 |
| Avocado · volume | region Pittsburgh | TCN | 1.674 | ARIMA | 1.712 | 1.415 |
| Avocado · volume | region Plains | Transformer | 2.987 | Seasonal naive | 1.438 | 1.438 |
| Avocado · volume | region Portland | ARIMA | 1.217 | Prophet | 0.682 | 1.126 |
| Avocado · volume | region RaleighGreensboro | Transformer | 3.307 | ARIMA | 3.586 | 2.587 |
| Avocado · volume | region RichmondNorfolk | TCN | 3.299 | SVM | 1.843 | 1.782 |
| Avocado · volume | region Roanoke | KNN | 1.749 | ARIMA | 3.144 | 2.057 |
| Avocado · volume | region Sacramento | TCN | 2.422 | Ensemble (top 3) | 1.536 | 1.486 |
| Avocado · volume | region SanDiego | XGBoost | 0.810 | Ensemble (top 3) | 0.860 | 1.052 |
| Avocado · volume | region SanFrancisco | LSTM | 1.930 | Croston (SBA) | 2.166 | 1.348 |
| Avocado · volume | region Seattle | CNN1D | 1.105 | Ensemble (top 3) | 0.772 | 1.396 |
| Avocado · volume | region SouthCarolina | TCN | 2.527 | Ensemble (top 3) | 2.325 | 1.482 |
| Avocado · volume | region SouthCentral | KNN | 1.930 | Random forest | 2.513 | 1.636 |
| Avocado · volume | region Southeast | Transformer | 2.299 | ARIMA | 1.782 | 1.075 |
| Avocado · volume | region Spokane | TCN | 1.547 | Theta | 0.669 | 1.245 |
| Avocado · volume | region StLouis | TCN | 1.299 | SVM | 0.933 | 1.316 |
| Avocado · volume | region Syracuse | GRU | 1.537 | Random forest | 0.859 | 0.776 |
| Avocado · volume | region Tampa | TCN | 1.846 | ARIMA | 1.498 | 1.120 |
| Avocado · volume | region TotalUS | Holt-Winters | 0.739 | Seasonal naive | 0.980 | 0.980 |
| Avocado · volume | region West | KNN | 0.778 | Ensemble (top 3) | 0.453 | 0.649 |
| Avocado · volume | region WestTexNewMexico | SARIMAX | 0.806 | Ensemble (top 3) | 0.686 | 0.785 |
| Avocado · average price | region TotalUS | ARIMA | 0.432 | MSTL | 0.494 | 0.727 |
| Rossmann · total + stores | All rows (total) | XGBoost | 1.276 | Prophet | 0.483 | 0.771 |
| Rossmann · total + stores | Store 8 | XGBoost | 1.240 | Prophet | 0.570 | 0.941 |
| Rossmann · total + stores | Store 25 | XGBoost | 1.045 | Prophet | 0.453 | 0.734 |
| Rossmann · total + stores | Store 33 | KNN | 1.089 | Ensemble (top 3) | 0.456 | 0.840 |
| Rossmann · total + stores | Store 37 | XGBoost | 1.119 | Prophet | 0.491 | 0.655 |
| Rossmann · total + stores | Store 39 | XGBoost | 0.901 | Prophet | 0.553 | 0.720 |
| Rossmann · total + stores | Store 43 | XGBoost | 0.976 | Holt-Winters | 0.349 | 0.769 |
| Rossmann · total + stores | Store 61 | XGBoost | 1.539 | Prophet | 0.610 | 0.820 |
| Rossmann · total + stores | Store 63 | XGBoost | 1.257 | Prophet | 0.545 | 0.931 |
| Rossmann · total + stores | Store 66 | XGBoost | 1.390 | Prophet | 0.516 | 0.730 |
| Rossmann · total + stores | Store 76 | SARIMA | 0.623 | Holt-Winters | 0.642 | 0.860 |
| Rossmann · total + stores | Store 80 | XGBoost | 1.370 | SARIMA | 0.458 | 0.713 |
| Rossmann · total + stores | Store 82 | XGBoost | 1.038 | Prophet | 0.483 | 0.757 |
| Rossmann · total + stores | Store 83 | KNN | 1.202 | SARIMAX | 0.396 | 0.777 |
| Rossmann · total + stores | Store 88 | XGBoost | 0.993 | Prophet | 0.493 | 0.746 |
| Rossmann · total + stores | Store 95 | Random forest | 0.874 | Prophet | 0.468 | 0.586 |
| Rossmann · total + stores | Store 98 | XGBoost | 1.220 | Prophet | 0.555 | 1.071 |
| Rossmann · total + stores | Store 116 | KNN | 1.269 | Prophet | 0.398 | 0.694 |
| Rossmann · total + stores | Store 119 | XGBoost | 1.328 | Ensemble (top 3) | 0.356 | 0.892 |
| Rossmann · total + stores | Store 120 | XGBoost | 1.170 | Prophet | 0.488 | 0.877 |
| Rossmann · total + stores | Store 129 | SARIMA | 0.670 | Ensemble (top 3) | 1.263 | 0.890 |
| Rossmann · total + stores | Store 132 | SARIMA | 0.828 | Ensemble (top 3) | 1.292 | 1.011 |
| Rossmann · total + stores | Store 136 | SARIMA | 0.591 | Ensemble (top 3) | 0.995 | 0.765 |
| Rossmann · total + stores | Store 142 | Random forest | 1.266 | SARIMA | 0.376 | 0.663 |
| Rossmann · total + stores | Store 145 | SARIMA | 0.601 | Prophet | 1.183 | 0.755 |
| Rossmann · total + stores | Store 151 | XGBoost | 1.182 | Prophet | 0.423 | 0.761 |
| Rossmann · total + stores | Store 158 | XGBoost | 1.470 | Prophet | 0.529 | 0.712 |
| Rossmann · total + stores | Store 161 | XGBoost | 1.343 | Prophet | 0.500 | 0.811 |
| Rossmann · total + stores | Store 168 | XGBoost | 1.130 | Prophet | 0.538 | 0.662 |
| Rossmann · total + stores | Store 172 | SARIMA | 0.600 | Holt-Winters | 0.564 | 0.720 |
| Rossmann · total + stores | Store 177 | XGBoost | 1.154 | Prophet | 0.531 | 0.929 |
| Rossmann · total + stores | Store 181 | SARIMA | 0.605 | SARIMA | 0.605 | 0.930 |
| Rossmann · total + stores | Store 184 | XGBoost | 1.054 | Prophet | 0.466 | 0.624 |
| Rossmann · total + stores | Store 187 | XGBoost | 1.465 | Ensemble (top 3) | 0.441 | 0.888 |
| Rossmann · total + stores | Store 188 | XGBoost | 1.281 | Prophet | 0.676 | 0.836 |
| Rossmann · total + stores | Store 189 | XGBoost | 1.121 | Prophet | 0.435 | 0.708 |
| Rossmann · total + stores | Store 204 | SARIMA | 0.546 | SARIMA | 0.549 | 0.649 |
| Rossmann · total + stores | Store 216 | XGBoost | 0.956 | Ensemble (top 3) | 0.367 | 0.670 |
| Rossmann · total + stores | Store 226 | XGBoost | 1.222 | Prophet | 0.464 | 0.644 |
| Rossmann · total + stores | Store 227 | SARIMA | 0.305 | Prophet | 0.433 | 0.741 |
| Rossmann · total + stores | Store 243 | SARIMA | 0.639 | Ensemble (top 3) | 1.271 | 0.823 |
| Rossmann · total + stores | Store 249 | XGBoost | 1.388 | Prophet | 0.509 | 1.033 |
| Rossmann · total + stores | Store 254 | XGBoost | 1.212 | Prophet | 0.543 | 0.631 |
| Rossmann · total + stores | Store 264 | XGBoost | 0.958 | SARIMAX | 0.405 | 0.813 |
| Rossmann · total + stores | Store 265 | XGBoost | 1.172 | Prophet | 0.523 | 0.892 |
| Rossmann · total + stores | Store 285 | XGBoost | 1.624 | SARIMA | 0.367 | 0.675 |
| Rossmann · total + stores | Store 292 | Random forest | 3.912 | Prophet | 3.089 | 6.863 |
| Rossmann · total + stores | Store 293 | XGBoost | 1.073 | Prophet | 0.494 | 0.767 |
| Rossmann · total + stores | Store 301 | XGBoost | 1.432 | Prophet | 0.438 | 0.750 |
| Rossmann · total + stores | Store 314 | Random forest | 1.040 | Prophet | 0.447 | 0.590 |
| Rossmann · total + stores | Store 320 | XGBoost | 1.476 | Prophet | 0.498 | 0.806 |
| Rossmann · total + stores | Store 328 | XGBoost | 1.180 | Prophet | 0.482 | 0.698 |
| Rossmann · total + stores | Store 334 | XGBoost | 1.227 | Prophet | 0.420 | 0.624 |
| Rossmann · total + stores | Store 340 | XGBoost | 1.269 | Ensemble (top 3) | 0.530 | 0.954 |
| Rossmann · total + stores | Store 348 | SVM | 1.304 | SARIMA | 0.484 | 0.740 |
| Rossmann · total + stores | Store 353 | SARIMA | 0.832 | SARIMAX | 0.629 | 0.935 |
| Rossmann · total + stores | Store 359 | XGBoost | 1.435 | SARIMA | 0.337 | 0.681 |
| Rossmann · total + stores | Store 363 | XGBoost | 1.371 | Prophet | 0.500 | 0.928 |
| Rossmann · total + stores | Store 365 | SARIMA | 0.627 | Ensemble (top 3) | 0.857 | 0.837 |
| Rossmann · total + stores | Store 367 | XGBoost | 1.033 | Ensemble (top 3) | 0.362 | 0.923 |
| Rossmann · total + stores | Store 378 | XGBoost | 1.364 | Ensemble (top 3) | 0.578 | 0.885 |
| Rossmann · total + stores | Store 380 | XGBoost | 1.072 | Prophet | 0.442 | 0.712 |
| Rossmann · total + stores | Store 381 | Random forest | 1.400 | Prophet | 0.481 | 0.703 |
| Rossmann · total + stores | Store 391 | XGBoost | 1.224 | Prophet | 0.436 | 0.844 |
| Rossmann · total + stores | Store 399 | SARIMA | 0.729 | Ensemble (top 3) | 1.287 | 1.120 |
| Rossmann · total + stores | Store 402 | Random forest | 1.194 | Prophet | 0.580 | 0.702 |
| Rossmann · total + stores | Store 403 | XGBoost | 1.429 | Theta | 0.568 | 0.555 |
| Rossmann · total + stores | Store 404 | XGBoost | 1.374 | Prophet | 0.547 | 0.763 |
| Rossmann · total + stores | Store 420 | SARIMA | 0.585 | AutoETS | 0.600 | 0.691 |
| Rossmann · total + stores | Store 421 | XGBoost | 1.979 | Prophet | 0.532 | 0.667 |
| Rossmann · total + stores | Store 422 | KNN | 1.314 | SARIMA | 0.432 | 0.791 |
| Rossmann · total + stores | Store 427 | SARIMA | 0.839 | Ensemble (top 3) | 1.432 | 1.117 |
| Rossmann · total + stores | Store 429 | SARIMA | 0.545 | Ensemble (top 3) | 1.091 | 0.715 |
| Rossmann · total + stores | Store 433 | XGBoost | 1.120 | Prophet | 0.583 | 0.836 |
| Rossmann · total + stores | Store 436 | XGBoost | 1.228 | Prophet | 0.460 | 0.616 |
| Rossmann · total + stores | Store 438 | XGBoost | 1.030 | Prophet | 0.493 | 1.027 |
| Rossmann · total + stores | Store 439 | XGBoost | 1.072 | Prophet | 0.466 | 0.788 |
| Rossmann · total + stores | Store 442 | Random forest | 1.070 | Prophet | 0.557 | 0.690 |
| Rossmann · total + stores | Store 452 | SARIMA | 0.457 | Prophet | 0.530 | 0.868 |
| Rossmann · total + stores | Store 453 | KNN | 1.761 | Prophet | 0.803 | 1.375 |
| Rossmann · total + stores | Store 456 | KNN | 1.081 | Prophet | 0.529 | 0.876 |
| Rossmann · total + stores | Store 458 | XGBoost | 1.475 | Prophet | 0.412 | 0.665 |
| Rossmann · total + stores | Store 461 | XGBoost | 1.301 | Ensemble (top 3) | 0.485 | 0.770 |
| Rossmann · total + stores | Store 463 | XGBoost | 1.240 | Prophet | 0.513 | 0.817 |
| Rossmann · total + stores | Store 465 | Random forest | 1.065 | Prophet | 0.507 | 0.617 |
| Rossmann · total + stores | Store 469 | KNN | 1.138 | Prophet | 0.561 | 0.927 |
| Rossmann · total + stores | Store 472 | XGBoost | 1.457 | SARIMA | 0.434 | 0.939 |
| Rossmann · total + stores | Store 473 | XGBoost | 0.969 | Prophet | 0.481 | 0.643 |
| Rossmann · total + stores | Store 479 | Random forest | 1.279 | Prophet | 0.533 | 0.657 |
| Rossmann · total + stores | Store 483 | XGBoost | 1.141 | Prophet | 0.459 | 0.875 |
| Rossmann · total + stores | Store 488 | XGBoost | 1.313 | Ensemble (top 3) | 0.475 | 0.767 |
| Rossmann · total + stores | Store 490 | SARIMA | 0.708 | Ensemble (top 3) | 0.657 | 0.726 |
| Rossmann · total + stores | Store 492 | SARIMA | 0.521 | Ensemble (top 3) | 1.240 | 0.745 |
| Rossmann · total + stores | Store 504 | XGBoost | 1.272 | Ensemble (top 3) | 0.424 | 0.961 |
| Rossmann · total + stores | Store 515 | XGBoost | 1.341 | Prophet | 0.612 | 0.800 |
| Rossmann · total + stores | Store 521 | KNN | 1.063 | Prophet | 0.443 | 0.635 |
| Rossmann · total + stores | Store 527 | XGBoost | 1.365 | Prophet | 0.616 | 0.856 |
| Rossmann · total + stores | Store 532 | KNN | 1.333 | Ensemble (top 3) | 0.421 | 0.743 |
| Rossmann · total + stores | Store 543 | XGBoost | 0.661 | SARIMA | 0.235 | 0.797 |
| Rossmann · total + stores | Store 546 | XGBoost | 1.606 | Prophet | 0.411 | 0.846 |
| Rossmann · total + stores | Store 547 | KNN | 1.855 | Ensemble (top 3) | 0.756 | 0.741 |
| Rossmann · total + stores | Store 549 | XGBoost | 1.704 | Prophet | 0.482 | 0.649 |
| Rossmann · total + stores | Store 562 | SARIMA | 0.514 | SARIMAX | 0.404 | 0.763 |
| Rossmann · total + stores | Store 572 | XGBoost | 1.121 | Prophet | 0.465 | 0.845 |
| Rossmann · total + stores | Store 580 | KNN | 1.338 | Prophet | 0.465 | 0.645 |
| Rossmann · total + stores | Store 587 | KNN | 1.858 | Ensemble (top 3) | 1.017 | 0.924 |
| Rossmann · total + stores | Store 589 | KNN | 1.253 | Prophet | 0.450 | 0.601 |
| Rossmann · total + stores | Store 592 | Random forest | 1.187 | SARIMA | 0.296 | 0.739 |
| Rossmann · total + stores | Store 598 | SARIMA | 0.507 | Holt-Winters | 0.547 | 0.766 |
| Rossmann · total + stores | Store 600 | KNN | 1.308 | Prophet | 0.584 | 0.977 |
| Rossmann · total + stores | Store 601 | XGBoost | 1.233 | Prophet | 0.485 | 0.784 |
| Rossmann · total + stores | Store 604 | KNN | 1.215 | Theta | 0.531 | 0.583 |
| Rossmann · total + stores | Store 606 | XGBoost | 1.192 | SARIMAX | 0.293 | 0.746 |
| Rossmann · total + stores | Store 630 | Random forest | 0.971 | Prophet | 0.383 | 0.482 |
| Rossmann · total + stores | Store 635 | XGBoost | 0.934 | Prophet | 0.484 | 0.803 |
| Rossmann · total + stores | Store 644 | SARIMAX | 0.516 | SARIMAX | 0.513 | 0.739 |
| Rossmann · total + stores | Store 646 | KNN | 1.568 | AutoETS | 0.586 | 0.665 |
| Rossmann · total + stores | Store 654 | XGBoost | 1.130 | Prophet | 0.498 | 0.787 |
| Rossmann · total + stores | Store 664 | XGBoost | 1.129 | Prophet | 0.511 | 0.851 |
| Rossmann · total + stores | Store 666 | XGBoost | 1.106 | Prophet | 0.602 | 0.842 |
| Rossmann · total + stores | Store 667 | XGBoost | 1.160 | Prophet | 0.532 | 0.718 |
| Rossmann · total + stores | Store 668 | XGBoost | 1.178 | Prophet | 0.492 | 0.797 |
| Rossmann · total + stores | Store 672 | KNN | 1.144 | Prophet | 0.479 | 0.592 |
| Rossmann · total + stores | Store 673 | KNN | 1.350 | Prophet | 0.595 | 0.919 |
| Rossmann · total + stores | Store 680 | KNN | 1.396 | Prophet | 0.586 | 0.837 |
| Rossmann · total + stores | Store 681 | Random forest | 1.381 | Prophet | 0.546 | 0.886 |
| Rossmann · total + stores | Store 683 | XGBoost | 0.992 | Prophet | 0.428 | 0.794 |
| Rossmann · total + stores | Store 692 | Random forest | 0.940 | Ensemble (top 3) | 0.445 | 0.702 |
| Rossmann · total + stores | Store 694 | SARIMA | 0.567 | Holt-Winters | 0.683 | 0.960 |
| Rossmann · total + stores | Store 698 | XGBoost | 1.571 | Prophet | 0.531 | 1.045 |
| Rossmann · total + stores | Store 701 | SARIMAX | 0.568 | SARIMA | 0.701 | 1.003 |
| Rossmann · total + stores | Store 708 | SARIMA | 0.540 | SARIMA | 0.523 | 0.995 |
| Rossmann · total + stores | Store 709 | Random forest | 1.407 | Ensemble (top 3) | 0.356 | 0.895 |
| Rossmann · total + stores | Store 710 | SARIMAX | 0.929 | Ensemble (top 3) | 1.576 | 1.179 |
| Rossmann · total + stores | Store 716 | SARIMA | 0.725 | Ensemble (top 3) | 0.706 | 0.778 |
| Rossmann · total + stores | Store 723 | KNN | 1.475 | Prophet | 0.676 | 0.783 |
| Rossmann · total + stores | Store 725 | XGBoost | 1.571 | Prophet | 0.542 | 0.754 |
| Rossmann · total + stores | Store 726 | XGBoost | 0.964 | Prophet | 0.449 | 0.676 |
| Rossmann · total + stores | Store 728 | KNN | 1.220 | Prophet | 0.414 | 0.806 |
| Rossmann · total + stores | Store 732 | SARIMA | 0.984 | Prophet | 0.642 | 1.389 |
| Rossmann · total + stores | Store 735 | XGBoost | 0.936 | Prophet | 0.457 | 0.626 |
| Rossmann · total + stores | Store 752 | XGBoost | 1.021 | Prophet | 0.537 | 0.646 |
| Rossmann · total + stores | Store 757 | XGBoost | 1.380 | Prophet | 0.577 | 0.821 |
| Rossmann · total + stores | Store 760 | XGBoost | 2.023 | Theta | 0.495 | 0.530 |
| Rossmann · total + stores | Store 766 | SARIMA | 0.580 | Ensemble (top 3) | 0.607 | 0.760 |
| Rossmann · total + stores | Store 771 | SARIMA | 0.627 | AutoETS | 0.630 | 0.698 |
| Rossmann · total + stores | Store 776 | XGBoost | 1.126 | Prophet | 0.571 | 0.728 |
| Rossmann · total + stores | Store 784 | SARIMA | 0.345 | Ensemble (top 3) | 0.327 | 0.852 |
| Rossmann · total + stores | Store 785 | KNN | 1.270 | Prophet | 0.660 | 0.767 |
| Rossmann · total + stores | Store 787 | KNN | 1.258 | Prophet | 0.451 | 0.751 |
| Rossmann · total + stores | Store 789 | KNN | 2.082 | Prophet | 0.513 | 0.723 |
| Rossmann · total + stores | Store 791 | KNN | 1.190 | Prophet | 0.627 | 0.913 |
| Rossmann · total + stores | Store 798 | Random forest | 1.122 | Prophet | 0.450 | 0.754 |
| Rossmann · total + stores | Store 802 | XGBoost | 1.235 | Prophet | 0.518 | 0.732 |
| Rossmann · total + stores | Store 804 | KNN | 1.823 | Ensemble (top 3) | 1.004 | 0.813 |
| Rossmann · total + stores | Store 811 | Random forest | 1.273 | Ensemble (top 3) | 0.432 | 0.800 |
| Rossmann · total + stores | Store 813 | XGBoost | 1.770 | Prophet | 0.513 | 0.743 |
| Rossmann · total + stores | Store 818 | XGBoost | 0.959 | Prophet | 0.494 | 0.777 |
| Rossmann · total + stores | Store 820 | KNN | 1.588 | Holt-Winters | 0.789 | 0.950 |
| Rossmann · total + stores | Store 832 | XGBoost | 1.297 | Ensemble (top 3) | 0.476 | 0.738 |
| Rossmann · total + stores | Store 835 | SARIMA | 0.321 | Prophet | 0.495 | 0.858 |
| Rossmann · total + stores | Store 837 | XGBoost | 1.404 | Ensemble (top 3) | 0.382 | 0.791 |
| Rossmann · total + stores | Store 840 | XGBoost | 1.305 | Ensemble (top 3) | 0.518 | 0.659 |
| Rossmann · total + stores | Store 843 | KNN | 1.203 | Prophet | 0.505 | 0.941 |
| Rossmann · total + stores | Store 844 | Random forest | 0.999 | Prophet | 0.492 | 0.815 |
| Rossmann · total + stores | Store 847 | XGBoost | 1.146 | Prophet | 0.503 | 0.666 |
| Rossmann · total + stores | Store 849 | XGBoost | 1.372 | SARIMA | 0.475 | 0.722 |
| Rossmann · total + stores | Store 861 | XGBoost | 1.375 | Prophet | 0.478 | 0.807 |
| Rossmann · total + stores | Store 871 | KNN | 1.722 | Prophet | 0.608 | 0.831 |
| Rossmann · total + stores | Store 875 | KNN | 1.031 | Ensemble (top 3) | 0.438 | 0.661 |
| Rossmann · total + stores | Store 880 | KNN | 1.532 | Prophet | 0.593 | 0.686 |
| Rossmann · total + stores | Store 890 | SARIMAX | 0.656 | Prophet | 3.349 | 0.986 |
| Rossmann · total + stores | Store 901 | XGBoost | 1.316 | Ensemble (top 3) | 0.529 | 0.929 |
| Rossmann · total + stores | Store 905 | SARIMA | 0.389 | Holt-Winters | 0.345 | 0.677 |
| Rossmann · total + stores | Store 906 | XGBoost | 1.107 | Prophet | 0.413 | 0.582 |
| Rossmann · total + stores | Store 908 | XGBoost | 0.876 | Prophet | 0.422 | 0.900 |
| Rossmann · total + stores | Store 913 | XGBoost | 1.054 | Ensemble (top 3) | 0.359 | 0.669 |
| Rossmann · total + stores | Store 933 | XGBoost | 1.262 | SARIMA | 0.405 | 0.752 |
| Rossmann · total + stores | Store 937 | XGBoost | 1.090 | Prophet | 0.573 | 0.815 |
| Rossmann · total + stores | Store 948 | SARIMA | 0.450 | SARIMA | 0.450 | 0.796 |
| Rossmann · total + stores | Store 966 | XGBoost | 1.515 | SARIMA | 0.305 | 0.632 |
| Rossmann · total + stores | Store 979 | XGBoost | 1.036 | Prophet | 0.466 | 0.843 |
| Rossmann · total + stores | Store 981 | XGBoost | 1.224 | Prophet | 0.479 | 0.643 |
| Rossmann · total + stores | Store 986 | XGBoost | 0.811 | Prophet | 0.415 | 0.794 |
| Rossmann · total + stores | Store 1024 | XGBoost | 1.264 | SARIMAX | 0.413 | 0.778 |
| Rossmann · total + stores | Store 1029 | KNN | 1.320 | Ensemble (top 3) | 0.351 | 0.780 |
| Rossmann · total + stores | Store 1038 | SARIMA | 0.511 | Prophet | 1.722 | 0.647 |
| Rossmann · total + stores | Store 1040 | XGBoost | 1.102 | Prophet | 0.485 | 0.781 |
| Rossmann · total + stores | Store 1043 | XGBoost | 1.063 | Prophet | 0.481 | 0.582 |
| Rossmann · total + stores | Store 1049 | KNN | 1.291 | Theta | 0.858 | 1.115 |
| Rossmann · total + stores | Store 1051 | KNN | 1.240 | Ensemble (top 3) | 0.453 | 1.019 |
| Rossmann · total + stores | Store 1053 | XGBoost | 0.972 | Prophet | 0.446 | 0.833 |
| Rossmann · total + stores | Store 1056 | SARIMA | 0.796 | Holt-Winters | 0.982 | 1.230 |
| Rossmann · total + stores | Store 1066 | XGBoost | 1.334 | Holt-Winters | 0.625 | 0.736 |
| Rossmann · total + stores | Store 1069 | XGBoost | 1.129 | Prophet | 0.542 | 0.764 |
| Rossmann · total + stores | Store 1072 | XGBoost | 1.244 | Prophet | 0.500 | 0.641 |
| Rossmann · total + stores | Store 1073 | KNN | 1.503 | Ensemble (top 3) | 0.991 | 1.541 |
| Rossmann · total + stores | Store 1082 | XGBoost | 1.215 | Prophet | 0.541 | 0.574 |
| Rossmann · total + stores | Store 1087 | XGBoost | 1.392 | Prophet | 0.481 | 0.798 |
| Rossmann · total + stores | Store 1094 | SARIMA | 0.745 | AutoETS | 0.748 | 1.029 |
| Rossmann · total + stores | Store 1111 | SARIMA | 0.429 | Holt-Winters | 0.484 | 0.862 |
| Favorita · total + stores | All rows (total) | XGBoost | 1.415 | Ensemble (top 3) | 0.683 | 0.690 |
| Favorita · total + stores | store_nbr 1 | SARIMAX | 0.828 | SARIMA | 0.776 | 0.737 |
| Favorita · total + stores | store_nbr 2 | SARIMAX | 1.050 | Ensemble (top 3) | 0.644 | 0.698 |
| Favorita · total + stores | store_nbr 3 | SARIMAX | 0.784 | AutoETS | 0.644 | 0.713 |
| Favorita · total + stores | store_nbr 4 | SARIMAX | 0.911 | Holt-Winters | 0.672 | 0.646 |
| Favorita · total + stores | store_nbr 5 | SARIMAX | 0.968 | Ensemble (top 3) | 0.637 | 0.673 |
| Favorita · total + stores | store_nbr 6 | XGBoost | 1.364 | Prophet | 0.704 | 0.519 |
| Favorita · total + stores | store_nbr 7 | ARIMA | 0.826 | Ensemble (top 3) | 0.554 | 0.681 |
| Favorita · total + stores | store_nbr 8 | SARIMAX | 1.008 | SARIMAX | 0.884 | 0.722 |
| Favorita · total + stores | store_nbr 9 | XGBoost | 0.821 | Ensemble (top 3) | 0.588 | 0.634 |
| Favorita · total + stores | store_nbr 10 | XGBoost | 0.846 | Ensemble (top 3) | 0.940 | 1.027 |
| Favorita · total + stores | store_nbr 11 | XGBoost | 0.679 | Ensemble (top 3) | 0.594 | 0.677 |
| Favorita · total + stores | store_nbr 12 | SARIMAX | 0.967 | Theta | 0.936 | 0.927 |
| Favorita · total + stores | store_nbr 13 | SARIMA | 0.757 | Ensemble (top 3) | 0.805 | 0.822 |
| Favorita · total + stores | store_nbr 14 | XGBoost | 1.486 | Ensemble (top 3) | 1.136 | 1.182 |
| Favorita · total + stores | store_nbr 15 | XGBoost | 0.836 | Theta | 0.669 | 0.565 |
| Favorita · total + stores | store_nbr 16 | SARIMA | 0.761 | Ensemble (top 3) | 0.767 | 0.941 |
| Favorita · total + stores | store_nbr 17 | SARIMAX | 0.844 | Ensemble (top 3) | 0.735 | 0.629 |
| Favorita · total + stores | store_nbr 18 | SARIMA | 0.771 | Holt-Winters | 0.659 | 0.670 |
| Favorita · total + stores | store_nbr 19 | SARIMAX | 0.634 | Ensemble (top 3) | 0.718 | 0.950 |
| Favorita · total + stores | store_nbr 20 | SARIMAX | 1.362 | Ensemble (top 3) | 1.383 | 1.324 |
| Favorita · total + stores | store_nbr 21 | SARIMAX | 1.810 | Ensemble (top 3) | 2.512 | 2.071 |
| Favorita · total + stores | store_nbr 22 | ARIMA | 1.790 | Ensemble (top 3) | 1.887 | 1.990 |
| Favorita · total + stores | store_nbr 23 | XGBoost | 0.975 | AutoETS | 0.562 | 0.568 |
| Favorita · total + stores | store_nbr 24 | SARIMA | 0.739 | Ensemble (top 3) | 0.717 | 0.814 |
| Favorita · total + stores | store_nbr 25 | XGBoost | 1.022 | Seasonal naive | 0.946 | 0.946 |
| Favorita · total + stores | store_nbr 26 | XGBoost | 0.897 | Prophet | 0.615 | 0.875 |
| Favorita · total + stores | store_nbr 27 | Random forest | 2.142 | AutoETS | 1.026 | 1.210 |
| Favorita · total + stores | store_nbr 28 | XGBoost | 1.966 | Prophet | 1.127 | 0.996 |
| Favorita · total + stores | store_nbr 29 | SARIMAX | 1.521 | Ensemble (top 3) | 1.443 | 1.661 |
| Favorita · total + stores | store_nbr 30 | SARIMAX | 1.494 | Prophet | 1.540 | 3.754 |
| Favorita · total + stores | store_nbr 31 | XGBoost | 1.441 | Ensemble (top 3) | 0.879 | 1.125 |
| Favorita · total + stores | store_nbr 32 | XGBoost | 1.024 | Ensemble (top 3) | 0.989 | 2.131 |
| Favorita · total + stores | store_nbr 33 | XGBoost | 1.112 | Ensemble (top 3) | 0.658 | 0.657 |
| Favorita · total + stores | store_nbr 34 | XGBoost | 0.708 | SARIMAX | 0.515 | 0.655 |
| Favorita · total + stores | store_nbr 35 | XGBoost | 1.059 | Ensemble (top 3) | 0.645 | 0.839 |
| Favorita · total + stores | store_nbr 36 | SARIMAX | 0.808 | Theta | 0.986 | 1.099 |
| Favorita · total + stores | store_nbr 37 | CNN1D | 1.041 | SARIMAX | 1.013 | 0.942 |
| Favorita · total + stores | store_nbr 38 | SARIMA | 1.204 | Ensemble (top 3) | 1.343 | 2.110 |
| Favorita · total + stores | store_nbr 39 | SARIMAX | 1.202 | Ensemble (top 3) | 0.948 | 1.120 |
| Favorita · total + stores | store_nbr 40 | SARIMA | 1.413 | Ensemble (top 3) | 1.511 | 1.480 |
| Favorita · total + stores | store_nbr 41 | XGBoost | 2.216 | Prophet | 1.133 | 1.624 |
| Favorita · total + stores | store_nbr 42 | SARIMAX | 1.855 | Ensemble (top 3) | 1.630 | 2.018 |
| Favorita · total + stores | store_nbr 43 | SARIMA | 0.879 | MSTL | 1.136 | 0.997 |
| Favorita · total + stores | store_nbr 44 | SARIMAX | 0.771 | AutoETS | 0.660 | 0.624 |
| Favorita · total + stores | store_nbr 45 | SARIMAX | 0.708 | Ensemble (top 3) | 0.559 | 0.695 |
| Favorita · total + stores | store_nbr 46 | XGBoost | 1.493 | Ensemble (top 3) | 0.688 | 0.673 |
| Favorita · total + stores | store_nbr 47 | XGBoost | 1.339 | Ensemble (top 3) | 0.615 | 0.776 |
| Favorita · total + stores | store_nbr 48 | XGBoost | 1.291 | Ensemble (top 3) | 0.623 | 0.751 |
| Favorita · total + stores | store_nbr 49 | SARIMAX | 0.904 | Ensemble (top 3) | 0.732 | 0.732 |
| Favorita · total + stores | store_nbr 50 | SARIMAX | 0.813 | SARIMA | 0.756 | 0.721 |
| Favorita · total + stores | store_nbr 51 | SARIMAX | 0.996 | SARIMA | 0.659 | 0.702 |
| Favorita · total + stores | store_nbr 52 | Prophet | 90.537 | Seasonal naive | 10.704 | 10.704 |
| Favorita · total + stores | store_nbr 53 | SARIMAX | 0.962 | AutoETS | 0.778 | 0.866 |
| Favorita · total + stores | store_nbr 54 | XGBoost | 2.211 | Prophet | 1.214 | 1.313 |
| Favorita · store × family | store_family 1 / GROCERY I | SARIMA | 0.774 | Prophet | 0.682 | 0.768 |
| Favorita · store × family | store_family 2 / BEVERAGES | SARIMAX | 1.270 | AutoETS | 1.101 | 1.236 |
| Favorita · store × family | store_family 2 / CELEBRATION | SARIMA | 1.061 | SARIMAX | 1.173 | 1.482 |
| Favorita · store × family | store_family 2 / GROCERY II | SARIMAX | 1.658 | SARIMAX | 1.607 | 2.161 |
| Favorita · store × family | store_family 3 / AUTOMOTIVE | SARIMA | 0.657 | SARIMAX | 0.638 | 1.020 |
| Favorita · store × family | store_family 3 / BABY CARE | Prophet | 3.078 | Moving average | 3.356 | 4.073 |
| Favorita · store × family | store_family 3 / BEAUTY | SARIMA | 0.984 | SARIMA | 0.971 | 1.022 |
| Favorita · store × family | store_family 3 / BOOKS | Prophet | 0.000 | Prophet | 0.000 | 0.000 |
| Favorita · store × family | store_family 3 / LIQUOR,WINE,BEER | XGBoost | 1.061 | Holt-Winters | 0.454 | 0.507 |
| Favorita · store × family | store_family 3 / PET SUPPLIES | SARIMAX | 1.349 | Ensemble (top 3) | 1.420 | 1.342 |
| Favorita · store × family | store_family 3 / POULTRY | XGBoost | 1.559 | Ensemble (top 3) | 0.646 | 0.669 |
| Favorita · store × family | store_family 4 / HOME AND KITCHEN II | Moving average | 0.845 | Ensemble (top 3) | 0.833 | 0.773 |
| Favorita · store × family | store_family 4 / LADIESWEAR | SARIMAX | 1.080 | Ensemble (top 3) | 1.136 | 0.976 |
| Favorita · store × family | store_family 4 / MEATS | SARIMA | 1.145 | Ensemble (top 3) | 1.264 | 1.360 |
| Favorita · store × family | store_family 4 / PET SUPPLIES | SARIMAX | 1.308 | Ensemble (top 3) | 1.157 | 1.222 |
| Favorita · store × family | store_family 4 / PREPARED FOODS | SARIMAX | 0.604 | Ensemble (top 3) | 0.622 | 0.658 |
| Favorita · store × family | store_family 4 / SEAFOOD | SARIMA | 0.521 | AutoETS | 0.402 | 0.552 |
| Favorita · store × family | store_family 5 / BEVERAGES | SARIMAX | 1.221 | SARIMAX | 1.221 | 1.191 |
| Favorita · store × family | store_family 5 / CLEANING | XGBoost | 0.944 | Ensemble (top 3) | 0.936 | 0.941 |
| Favorita · store × family | store_family 5 / LIQUOR,WINE,BEER | XGBoost | 1.013 | Ensemble (top 3) | 0.373 | 0.530 |
| Favorita · store × family | store_family 5 / PRODUCE | LSTM | 0.968 | SARIMA | 0.581 | 0.616 |
| Favorita · store × family | store_family 6 / BEVERAGES | SARIMAX | 1.061 | Ensemble (top 3) | 0.761 | 0.645 |
| Favorita · store × family | store_family 7 / BEVERAGES | SARIMA | 1.739 | ARIMA | 0.889 | 0.883 |
| Favorita · store × family | store_family 7 / EGGS | XGBoost | 1.056 | Prophet | 0.632 | 0.960 |
| Favorita · store × family | store_family 7 / LAWN AND GARDEN | Moving average | 1.187 | Ensemble (top 3) | 1.200 | 1.222 |
| Favorita · store × family | store_family 7 / LIQUOR,WINE,BEER | Random forest | 1.259 | SARIMAX | 0.468 | 0.490 |
| Favorita · store × family | store_family 7 / MEATS | SARIMA | 0.591 | SARIMAX | 0.596 | 0.644 |
| Favorita · store × family | store_family 7 / SCHOOL AND OFFICE SUPPLIES | Prophet | 1.065 | Prophet | 1.065 | 1.065 |
| Favorita · store × family | store_family 8 / HOME CARE | SARIMAX | 1.417 | Ensemble (top 3) | 1.192 | 1.096 |
| Favorita · store × family | store_family 8 / LAWN AND GARDEN | SARIMA | 0.951 | Prophet | 1.164 | 1.095 |
| Favorita · store × family | store_family 8 / POULTRY | XGBoost | 1.790 | Prophet | 0.640 | 0.897 |
| Favorita · store × family | store_family 8 / SCHOOL AND OFFICE SUPPLIES | Prophet | 2.176 | Prophet | 2.176 | 2.176 |
| Favorita · store × family | store_family 9 / AUTOMOTIVE | CNN1D | 0.649 | SARIMA | 0.612 | 0.748 |
| Favorita · store × family | store_family 9 / CLEANING | XGBoost | 0.903 | Ensemble (top 3) | 0.699 | 0.833 |
| Favorita · store × family | store_family 9 / HARDWARE | CNN1D | 0.695 | Prophet | 0.559 | 0.590 |
| Favorita · store × family | store_family 9 / HOME CARE | SARIMAX | 1.069 | Ensemble (top 3) | 0.723 | 0.728 |
| Favorita · store × family | store_family 9 / POULTRY | SARIMAX | 0.764 | Ensemble (top 3) | 0.617 | 0.653 |
| Favorita · store × family | store_family 9 / SCHOOL AND OFFICE SUPPLIES | TCN | 3.910 | Exp. smoothing | 17.584 | 17.482 |
| Favorita · store × family | store_family 9 / SEAFOOD | Random forest | 0.652 | SARIMAX | 0.576 | 0.804 |
| Favorita · store × family | store_family 10 / CELEBRATION | SARIMA | 1.078 | Ensemble (top 3) | 1.153 | 1.615 |
| Favorita · store × family | store_family 10 / LAWN AND GARDEN | CNN1D | 0.000 | Exp. smoothing | 0.000 | 0.000 |
| Favorita · store × family | store_family 10 / PET SUPPLIES | Prophet | 2.074 | Ensemble (top 3) | 1.909 | 3.430 |
| Favorita · store × family | store_family 10 / PRODUCE | SARIMAX | 1.099 | Ensemble (top 3) | 0.998 | 1.149 |
| Favorita · store × family | store_family 11 / BREAD/BAKERY | Random forest | 1.011 | Ensemble (top 3) | 1.475 | 1.597 |
| Favorita · store × family | store_family 12 / BABY CARE | Prophet | 0.000 | Prophet | 0.000 | 0.000 |
| Favorita · store × family | store_family 12 / BOOKS | SARIMA | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 12 / FROZEN FOODS | ARIMA | 0.819 | Holt-Winters | 0.462 | 0.563 |
| Favorita · store × family | store_family 12 / PLAYERS AND ELECTRONICS | Moving average | 1.814 | SARIMAX | 1.726 | 2.245 |
| Favorita · store × family | store_family 13 / BEVERAGES | SARIMA | 0.917 | SARIMA | 0.904 | 0.898 |
| Favorita · store × family | store_family 13 / BOOKS | KNN | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 13 / DELI | XGBoost | 1.034 | Ensemble (top 3) | 0.661 | 1.102 |
| Favorita · store × family | store_family 13 / HOME AND KITCHEN II | SARIMA | 0.888 | Theta | 0.760 | 1.269 |
| Favorita · store × family | store_family 13 / HOME APPLIANCES | Prophet | 0.127 | Prophet | 0.127 | 0.759 |
| Favorita · store × family | store_family 13 / MAGAZINES | Moving average | 1.710 | Ensemble (top 3) | 1.894 | 2.140 |
| Favorita · store × family | store_family 13 / PERSONAL CARE | SARIMA | 0.736 | Prophet | 0.616 | 0.945 |
| Favorita · store × family | store_family 13 / PRODUCE | Moving average | 1.015 | Ensemble (top 3) | 1.068 | 1.171 |
| Favorita · store × family | store_family 14 / LINGERIE | LSTM | 0.527 | Ensemble (top 3) | 0.502 | 0.821 |
| Favorita · store × family | store_family 14 / PREPARED FOODS | ARIMA | 0.791 | SARIMA | 0.756 | 1.026 |
| Favorita · store × family | store_family 15 / CELEBRATION | Moving average | 0.844 | SVM | 0.837 | 0.885 |
| Favorita · store × family | store_family 15 / GROCERY I | XGBoost | 0.841 | Theta | 0.523 | 0.536 |
| Favorita · store × family | store_family 15 / HOME APPLIANCES | Prophet | 0.860 | Prophet | 0.860 | 0.860 |
| Favorita · store × family | store_family 15 / LINGERIE | ARIMA | 0.725 | ARIMA | 0.722 | 0.627 |
| Favorita · store × family | store_family 16 / BOOKS | KNN | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 16 / CELEBRATION | Moving average | 1.265 | SARIMAX | 1.161 | 1.220 |
| Favorita · store × family | store_family 16 / LIQUOR,WINE,BEER | SARIMAX | 0.665 | SARIMAX | 0.534 | 0.666 |
| Favorita · store × family | store_family 17 / BEVERAGES | SARIMAX | 0.867 | Prophet | 0.608 | 0.825 |
| Favorita · store × family | store_family 17 / BOOKS | KNN | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 17 / LADIESWEAR | SARIMAX | 1.068 | Prophet | 0.491 | 0.316 |
| Favorita · store × family | store_family 17 / POULTRY | Random forest | 1.275 | SARIMAX | 0.807 | 1.011 |
| Favorita · store × family | store_family 17 / PRODUCE | SARIMAX | 2.361 | SARIMA | 1.433 | 1.295 |
| Favorita · store × family | store_family 18 / HOME AND KITCHEN II | Moving average | 1.634 | SARIMA | 1.413 | 1.658 |
| Favorita · store × family | store_family 18 / LINGERIE | Moving average | 1.167 | SARIMAX | 1.088 | 1.218 |
| Favorita · store × family | store_family 18 / MAGAZINES | SARIMA | 1.425 | Ensemble (top 3) | 1.184 | 1.832 |
| Favorita · store × family | store_family 19 / CELEBRATION | Moving average | 0.982 | Ensemble (top 3) | 0.743 | 0.855 |
| Favorita · store × family | store_family 20 / CELEBRATION | ARIMA | 1.587 | Ensemble (top 3) | 1.518 | 2.756 |
| Favorita · store × family | store_family 20 / DAIRY | SARIMAX | 1.339 | Prophet | 1.104 | 0.841 |
| Favorita · store × family | store_family 20 / LINGERIE | SARIMA | 1.967 | Prophet | 1.912 | 2.105 |
| Favorita · store × family | store_family 20 / PET SUPPLIES | Moving average | 2.446 | AutoETS | 2.556 | 3.258 |
| Favorita · store × family | store_family 21 / LADIESWEAR | ARIMA | 1.546 | Ensemble (top 3) | 1.266 | 1.653 |
| Favorita · store × family | store_family 22 / CLEANING | ARIMA | 3.185 | Ensemble (top 3) | 3.150 | 3.262 |
| Favorita · store × family | store_family 22 / HOME AND KITCHEN I | Moving average | 1.222 | ARIMA | 0.895 | 0.943 |
| Favorita · store × family | store_family 22 / LINGERIE | Moving average | 2.153 | SARIMAX | 2.054 | 2.558 |
| Favorita · store × family | store_family 22 / PERSONAL CARE | ARIMA | 1.571 | Prophet | 1.419 | 1.742 |
| Favorita · store × family | store_family 23 / HARDWARE | Prophet | 2.675 | Prophet | 2.675 | 4.395 |
| Favorita · store × family | store_family 23 / PET SUPPLIES | Moving average | 1.304 | Ensemble (top 3) | 1.329 | 1.773 |
| Favorita · store × family | store_family 23 / PLAYERS AND ELECTRONICS | Moving average | 1.716 | Ensemble (top 3) | 1.668 | 2.709 |
| Favorita · store × family | store_family 24 / CELEBRATION | SARIMAX | 1.273 | ARIMA | 1.355 | 1.556 |
| Favorita · store × family | store_family 24 / DAIRY | Moving average | 1.123 | Ensemble (top 3) | 0.759 | 0.811 |
| Favorita · store × family | store_family 24 / LADIESWEAR | Moving average | 1.323 | Ensemble (top 3) | 1.377 | 1.624 |
| Favorita · store × family | store_family 25 / AUTOMOTIVE | SARIMA | 1.192 | SARIMA | 1.158 | 1.202 |
| Favorita · store × family | store_family 25 / HOME AND KITCHEN I | RNN | 0.860 | Ensemble (top 3) | 0.643 | 0.685 |
| Favorita · store × family | store_family 25 / MEATS | SARIMA | 0.864 | Ensemble (top 3) | 0.843 | 1.023 |
| Favorita · store × family | store_family 26 / AUTOMOTIVE | SARIMA | 0.911 | Ensemble (top 3) | 0.998 | 1.281 |
| Favorita · store × family | store_family 26 / BOOKS | Prophet | 0.000 | SARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 26 / DELI | XGBoost | 0.954 | Prophet | 0.756 | 0.847 |
| Favorita · store × family | store_family 26 / HOME AND KITCHEN I | Moving average | 1.347 | SARIMA | 1.096 | 1.096 |
| Favorita · store × family | store_family 26 / HOME APPLIANCES | Prophet | 1.305 | Prophet | 1.305 | 1.196 |
| Favorita · store × family | store_family 27 / HOME AND KITCHEN I | Moving average | 2.576 | Moving average | 2.461 | 3.331 |
| Favorita · store × family | store_family 27 / LAWN AND GARDEN | SARIMA | 1.148 | Ensemble (top 3) | 1.497 | 1.997 |
| Favorita · store × family | store_family 27 / LIQUOR,WINE,BEER | SARIMA | 0.728 | Ensemble (top 3) | 0.629 | 0.731 |
| Favorita · store × family | store_family 28 / HARDWARE | SARIMA | 0.884 | Ensemble (top 3) | 0.784 | 0.733 |
| Favorita · store × family | store_family 28 / HOME AND KITCHEN II | SARIMA | 1.293 | SARIMA | 1.272 | 1.616 |
| Favorita · store × family | store_family 28 / PLAYERS AND ELECTRONICS | SARIMAX | 1.252 | AutoETS | 1.118 | 1.301 |
| Favorita · store × family | store_family 29 / BEVERAGES | Moving average | 2.386 | Ensemble (top 3) | 1.898 | 2.169 |
| Favorita · store × family | store_family 29 / GROCERY I | SARIMAX | 1.375 | Ensemble (top 3) | 1.226 | 1.468 |
| Favorita · store × family | store_family 29 / HOME AND KITCHEN II | ARIMA | 1.411 | Ensemble (top 3) | 1.121 | 1.830 |
| Favorita · store × family | store_family 29 / LINGERIE | Moving average | 2.403 | Prophet | 1.390 | 2.801 |
| Favorita · store × family | store_family 29 / POULTRY | SARIMA | 1.495 | Prophet | 1.198 | 1.701 |
| Favorita · store × family | store_family 30 / BOOKS | RNN | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 30 / CLEANING | SARIMA | 1.488 | Ensemble (top 3) | 2.255 | 2.504 |
| Favorita · store × family | store_family 30 / HOME AND KITCHEN II | Moving average | 1.015 | SARIMAX | 1.000 | 1.537 |
| Favorita · store × family | store_family 30 / LADIESWEAR | Prophet | 1.030 | Prophet | 1.030 | 1.674 |
| Favorita · store × family | store_family 30 / PREPARED FOODS | SARIMA | 0.677 | Ensemble (top 3) | 0.726 | 0.948 |
| Favorita · store × family | store_family 31 / BREAD/BAKERY | XGBoost | 1.552 | Ensemble (top 3) | 0.862 | 0.924 |
| Favorita · store × family | store_family 31 / EGGS | SARIMA | 0.663 | Holt-Winters | 0.638 | 0.905 |
| Favorita · store × family | store_family 31 / FROZEN FOODS | SARIMA | 0.726 | Ensemble (top 3) | 0.377 | 0.349 |
| Favorita · store × family | store_family 31 / LADIESWEAR | SARIMA | 0.939 | Ensemble (top 3) | 1.012 | 0.902 |
| Favorita · store × family | store_family 31 / LIQUOR,WINE,BEER | RNN | 0.545 | SARIMAX | 0.433 | 0.323 |
| Favorita · store × family | store_family 31 / POULTRY | SARIMA | 0.592 | Ensemble (top 3) | 0.577 | 0.813 |
| Favorita · store × family | store_family 32 / GROCERY II | SARIMA | 0.990 | Prophet | 1.114 | 0.827 |
| Favorita · store × family | store_family 33 / AUTOMOTIVE | SARIMA | 0.729 | Holt-Winters | 0.801 | 0.875 |
| Favorita · store × family | store_family 33 / HOME APPLIANCES | Prophet | 0.910 | Prophet | 0.910 | 1.023 |
| Favorita · store × family | store_family 33 / LADIESWEAR | KNN | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 33 / LAWN AND GARDEN | GRU | 0.000 | Exp. smoothing | 0.000 | 0.000 |
| Favorita · store × family | store_family 33 / LINGERIE | SARIMAX | 0.614 | Ensemble (top 3) | 0.587 | 0.797 |
| Favorita · store × family | store_family 33 / MEATS | SARIMA | 0.820 | Theta | 0.760 | 0.875 |
| Favorita · store × family | store_family 34 / BOOKS | BiLSTM | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 34 / BREAD/BAKERY | ARIMA | 0.825 | SARIMAX | 0.789 | 1.034 |
| Favorita · store × family | store_family 35 / GROCERY II | SARIMA | 1.821 | SARIMAX | 2.137 | 2.315 |
| Favorita · store × family | store_family 35 / HOME APPLIANCES | Prophet | 0.622 | Prophet | 0.622 | 1.244 |
| Favorita · store × family | store_family 35 / MEATS | XGBoost | 1.534 | Holt-Winters | 0.841 | 1.267 |
| Favorita · store × family | store_family 36 / BEAUTY | ARIMA | 0.805 | Ensemble (top 3) | 1.150 | 0.900 |
| Favorita · store × family | store_family 36 / DAIRY | SARIMA | 0.828 | Ensemble (top 3) | 0.728 | 0.614 |
| Favorita · store × family | store_family 36 / FROZEN FOODS | SARIMA | 0.900 | Ensemble (top 3) | 0.642 | 0.759 |
| Favorita · store × family | store_family 36 / GROCERY I | KNN | 0.934 | Ensemble (top 3) | 0.637 | 1.061 |
| Favorita · store × family | store_family 36 / PET SUPPLIES | Moving average | 2.302 | Exp. smoothing | 2.103 | 2.624 |
| Favorita · store × family | store_family 38 / BABY CARE | Prophet | 0.000 | SARIMA | 0.704 | 0.000 |
| Favorita · store × family | store_family 38 / GROCERY I | XGBoost | 1.324 | Prophet | 0.867 | 0.875 |
| Favorita · store × family | store_family 38 / GROCERY II | BiLSTM | 0.932 | SARIMA | 0.782 | 0.865 |
| Favorita · store × family | store_family 38 / HARDWARE | RNN | 0.771 | AutoETS | 0.737 | 0.671 |
| Favorita · store × family | store_family 38 / PET SUPPLIES | SARIMA | 1.400 | SARIMA | 1.400 | 1.548 |
| Favorita · store × family | store_family 39 / HARDWARE | XGBoost | 0.969 | SARIMA | 0.769 | 1.009 |
| Favorita · store × family | store_family 39 / LINGERIE | SARIMA | 0.945 | SARIMAX | 1.045 | 1.269 |
| Favorita · store × family | store_family 39 / PRODUCE | SARIMAX | 2.246 | Ensemble (top 3) | 1.892 | 1.589 |
| Favorita · store × family | store_family 40 / BABY CARE | Prophet | 0.506 | Prophet | 0.506 | 1.663 |
| Favorita · store × family | store_family 40 / HOME AND KITCHEN I | BiLSTM | 0.618 | Exp. smoothing | 0.825 | 1.194 |
| Favorita · store × family | store_family 40 / HOME AND KITCHEN II | ARIMA | 0.955 | AutoETS | 0.923 | 1.020 |
| Favorita · store × family | store_family 40 / MAGAZINES | Moving average | 1.460 | SARIMAX | 1.433 | 2.006 |
| Favorita · store × family | store_family 40 / MEATS | SARIMA | 0.561 | Prophet | 0.671 | 0.578 |
| Favorita · store × family | store_family 40 / POULTRY | SARIMAX | 0.852 | AutoETS | 0.941 | 1.079 |
| Favorita · store × family | store_family 41 / BEVERAGES | KNN | 3.515 | Ensemble (top 3) | 2.479 | 3.966 |
| Favorita · store × family | store_family 41 / GROCERY II | SARIMA | 1.540 | Ensemble (top 3) | 2.227 | 2.603 |
| Favorita · store × family | store_family 41 / HOME CARE | SARIMAX | 1.357 | SARIMAX | 1.280 | 1.418 |
| Favorita · store × family | store_family 42 / BREAD/BAKERY | SARIMAX | 2.129 | SARIMAX | 2.125 | 2.186 |
| Favorita · store × family | store_family 42 / MEATS | ARIMA | 1.920 | Prophet | 2.221 | 2.619 |
| Favorita · store × family | store_family 42 / PET SUPPLIES | Moving average | 2.068 | Holt-Winters | 2.163 | 3.480 |
| Favorita · store × family | store_family 42 / SCHOOL AND OFFICE SUPPLIES | Prophet | 0.509 | Prophet | 0.509 | 0.509 |
| Favorita · store × family | store_family 43 / BEVERAGES | SARIMA | 1.181 | Ensemble (top 3) | 1.115 | 1.335 |
| Favorita · store × family | store_family 43 / BOOKS | SVM | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 43 / DAIRY | SARIMA | 1.075 | SARIMA | 1.088 | 1.153 |
| Favorita · store × family | store_family 43 / EGGS | SARIMA | 1.099 | AutoETS | 1.115 | 1.244 |
| Favorita · store × family | store_family 43 / LADIESWEAR | Exp. smoothing | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 44 / BABY CARE | Transformer | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 44 / BEAUTY | SARIMA | 0.842 | Prophet | 0.975 | 1.217 |
| Favorita · store × family | store_family 44 / CLEANING | XGBoost | 1.285 | Prophet | 0.944 | 0.936 |
| Favorita · store × family | store_family 44 / HARDWARE | TCN | 0.771 | Ensemble (top 3) | 0.736 | 1.034 |
| Favorita · store × family | store_family 44 / HOME AND KITCHEN II | SARIMAX | 0.898 | SARIMAX | 0.870 | 1.377 |
| Favorita · store × family | store_family 44 / PREPARED FOODS | SARIMAX | 0.600 | Ensemble (top 3) | 0.368 | 0.535 |
| Favorita · store × family | store_family 45 / LINGERIE | GRU | 0.826 | Prophet | 0.712 | 1.020 |
| Favorita · store × family | store_family 45 / POULTRY | SARIMAX | 0.629 | Prophet | 0.618 | 0.585 |
| Favorita · store × family | store_family 45 / SCHOOL AND OFFICE SUPPLIES | SARIMA | 7.863 | Prophet | 48.007 | 49.137 |
| Favorita · store × family | store_family 46 / BEAUTY | Random forest | 1.520 | Ensemble (top 3) | 1.059 | 1.398 |
| Favorita · store × family | store_family 46 / BOOKS | Prophet | 1.128 | Prophet | 1.128 | 1.128 |
| Favorita · store × family | store_family 46 / DAIRY | SARIMA | 0.965 | Prophet | 0.870 | 0.793 |
| Favorita · store × family | store_family 46 / LAWN AND GARDEN | Moving average | 1.334 | Prophet | 1.402 | 1.679 |
| Favorita · store × family | store_family 46 / MEATS | Random forest | 1.475 | AutoETS | 0.561 | 0.596 |
| Favorita · store × family | store_family 46 / PLAYERS AND ELECTRONICS | SARIMA | 1.538 | Ensemble (top 3) | 1.731 | 1.565 |
| Favorita · store × family | store_family 47 / BABY CARE | Prophet | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 47 / BEVERAGES | SARIMA | 0.869 | Ensemble (top 3) | 0.891 | 1.075 |
| Favorita · store × family | store_family 47 / EGGS | XGBoost | 1.415 | Prophet | 0.724 | 0.532 |
| Favorita · store × family | store_family 47 / FROZEN FOODS | SARIMAX | 1.001 | Prophet | 0.202 | 0.236 |
| Favorita · store × family | store_family 47 / GROCERY I | XGBoost | 1.089 | Prophet | 0.860 | 0.711 |
| Favorita · store × family | store_family 48 / BABY CARE | KNN | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 48 / BEVERAGES | SARIMAX | 1.138 | Ensemble (top 3) | 0.947 | 1.098 |
| Favorita · store × family | store_family 48 / BREAD/BAKERY | Random forest | 1.605 | Ensemble (top 3) | 0.725 | 0.705 |
| Favorita · store × family | store_family 48 / HOME AND KITCHEN I | SARIMAX | 0.620 | Theta | 0.480 | 0.796 |
| Favorita · store × family | store_family 48 / MAGAZINES | SARIMA | 1.401 | Ensemble (top 3) | 1.323 | 1.367 |
| Favorita · store × family | store_family 49 / BEVERAGES | SARIMAX | 1.147 | Holt-Winters | 0.857 | 0.902 |
| Favorita · store × family | store_family 49 / HOME AND KITCHEN II | ARIMA | 1.130 | Ensemble (top 3) | 1.927 | 2.323 |
| Favorita · store × family | store_family 50 / BEVERAGES | SARIMAX | 1.364 | SARIMA | 1.085 | 1.087 |
| Favorita · store × family | store_family 50 / DAIRY | XGBoost | 1.470 | Ensemble (top 3) | 0.989 | 0.888 |
| Favorita · store × family | store_family 50 / LINGERIE | SARIMA | 0.585 | SVM | 0.557 | 0.737 |
| Favorita · store × family | store_family 50 / PRODUCE | SARIMA | 0.741 | SARIMA | 0.741 | 0.770 |
| Favorita · store × family | store_family 52 / BOOKS | Holt-Winters | 0.000 | ARIMA | 0.000 | 0.000 |
| Favorita · store × family | store_family 52 / GROCERY I | Prophet | 78.063 | Seasonal naive | 10.902 | 10.902 |
| Favorita · store × family | store_family 52 / PREPARED FOODS | Prophet | 64.113 | ARIMA | 14.038 | 13.610 |
| Favorita · store × family | store_family 53 / BABY CARE | Prophet | 1.619 | Exp. smoothing | 32.922 | 56.652 |
| Favorita · store × family | store_family 53 / DAIRY | SARIMAX | 0.933 | AutoETS | 1.082 | 1.075 |
| Favorita · store × family | store_family 54 / FROZEN FOODS | XGBoost | 1.394 | Ensemble (top 3) | 1.191 | 0.918 |
| Favorita · store × family | store_family 54 / HOME APPLIANCES | Prophet | 0.239 | Prophet | 0.239 | 0.836 |
| Store Item · total + stores | All rows (total) | XGBoost | 2.841 | Holt-Winters | 3.109 | 10.018 |
| Store Item · total + stores | store 1 | SARIMAX | 3.399 | MSTL | 1.078 | 6.927 |
| Store Item · total + stores | store 2 | SARIMAX | 3.441 | MSTL | 1.031 | 7.610 |
| Store Item · total + stores | store 3 | SARIMAX | 5.703 | Ensemble (top 3) | 1.654 | 7.463 |
| Store Item · total + stores | store 4 | SARIMAX | 2.847 | MSTL | 0.871 | 7.129 |
| Store Item · total + stores | store 5 | SARIMAX | 3.368 | Ensemble (top 3) | 2.247 | 6.846 |
| Store Item · total + stores | store 6 | SARIMAX | 3.310 | MSTL | 1.008 | 6.913 |
| Store Item · total + stores | store 7 | SARIMAX | 3.844 | Theta | 3.436 | 7.094 |
| Store Item · total + stores | store 8 | XGBoost | 2.141 | MSTL | 1.071 | 7.585 |
| Store Item · total + stores | store 9 | SARIMA | 3.444 | Ensemble (top 3) | 2.412 | 7.125 |
| Store Item · total + stores | store 10 | XGBoost | 2.163 | Ensemble (top 3) | 1.586 | 7.487 |
| Store Item · store × item | store_item 1 / 4 | SARIMA | 1.519 | Prophet | 0.681 | 1.549 |
| Store Item · store × item | store_item 1 / 8 | SARIMAX | 1.598 | Prophet | 1.006 | 2.203 |
| Store Item · store × item | store_item 1 / 9 | SARIMAX | 1.352 | SARIMA | 2.086 | 2.289 |
| Store Item · store × item | store_item 1 / 11 | SARIMA | 1.703 | Prophet | 0.843 | 2.085 |
| Store Item · store × item | store_item 1 / 19 | Prophet | 0.660 | Prophet | 0.660 | 1.979 |
| Store Item · store × item | store_item 1 / 21 | Random forest | 1.427 | Theta | 1.770 | 1.681 |
| Store Item · store × item | store_item 1 / 23 | SARIMAX | 0.957 | Holt-Winters | 1.727 | 2.072 |
| Store Item · store × item | store_item 1 / 29 | SARIMAX | 1.761 | SARIMA | 2.088 | 2.477 |
| Store Item · store × item | store_item 1 / 30 | SARIMA | 1.578 | SARIMA | 1.578 | 1.481 |
| Store Item · store × item | store_item 1 / 33 | Random forest | 0.708 | Theta | 1.501 | 1.431 |
| Store Item · store × item | store_item 1 / 35 | SARIMA | 2.838 | Ensemble (top 3) | 2.079 | 3.151 |
| Store Item · store × item | store_item 1 / 36 | SARIMAX | 1.127 | Prophet | 0.682 | 2.193 |
| Store Item · store × item | store_item 1 / 37 | SARIMAX | 0.880 | Ensemble (top 3) | 1.062 | 1.640 |
| Store Item · store × item | store_item 1 / 43 | KNN | 1.938 | Prophet | 0.915 | 1.386 |
| Store Item · store × item | store_item 1 / 45 | Random forest | 0.999 | Prophet | 0.751 | 2.146 |
| Store Item · store × item | store_item 1 / 46 | Random forest | 0.926 | Prophet | 0.559 | 2.476 |
| Store Item · store × item | store_item 1 / 48 | SARIMA | 1.543 | Prophet | 0.601 | 1.696 |
| Store Item · store × item | store_item 1 / 49 | Random forest | 0.794 | Prophet | 0.670 | 1.041 |
| Store Item · store × item | store_item 2 / 3 | SARIMAX | 1.045 | Prophet | 0.782 | 1.916 |
| Store Item · store × item | store_item 2 / 4 | Prophet | 0.741 | Ensemble (top 3) | 1.706 | 1.687 |
| Store Item · store × item | store_item 2 / 5 | SARIMAX | 0.889 | Theta | 1.603 | 1.950 |
| Store Item · store × item | store_item 2 / 6 | SARIMAX | 1.014 | Ensemble (top 3) | 1.160 | 2.313 |
| Store Item · store × item | store_item 2 / 7 | SARIMAX | 1.519 | Ensemble (top 3) | 0.877 | 2.194 |
| Store Item · store × item | store_item 2 / 9 | SARIMA | 2.197 | Prophet | 0.647 | 2.493 |
| Store Item · store × item | store_item 2 / 11 | SARIMAX | 1.676 | Prophet | 0.842 | 2.079 |
| Store Item · store × item | store_item 2 / 13 | SARIMAX | 1.397 | Ensemble (top 3) | 1.677 | 2.613 |
| Store Item · store × item | store_item 2 / 21 | Random forest | 1.058 | Theta | 2.203 | 3.021 |
| Store Item · store × item | store_item 2 / 22 | SARIMAX | 1.348 | Prophet | 0.688 | 2.239 |
| Store Item · store × item | store_item 2 / 24 | SARIMAX | 1.454 | Prophet | 0.877 | 2.227 |
| Store Item · store × item | store_item 2 / 27 | Random forest | 0.841 | Prophet | 0.617 | 1.315 |
| Store Item · store × item | store_item 2 / 29 | XGBoost | 1.058 | Prophet | 0.777 | 2.376 |
| Store Item · store × item | store_item 2 / 31 | SARIMAX | 2.354 | Prophet | 0.841 | 2.857 |
| Store Item · store × item | store_item 2 / 34 | SARIMAX | 1.537 | Theta | 1.802 | 2.072 |
| Store Item · store × item | store_item 2 / 35 | SARIMAX | 1.613 | Ensemble (top 3) | 1.167 | 2.689 |
| Store Item · store × item | store_item 2 / 38 | SARIMAX | 1.520 | Ensemble (top 3) | 1.754 | 2.734 |
| Store Item · store × item | store_item 2 / 39 | SARIMAX | 1.242 | Holt-Winters | 1.902 | 1.833 |
| Store Item · store × item | store_item 2 / 42 | Random forest | 1.140 | Ensemble (top 3) | 1.204 | 1.882 |
| Store Item · store × item | store_item 3 / 1 | SARIMAX | 0.876 | SARIMA | 1.030 | 1.029 |
| Store Item · store × item | store_item 3 / 3 | SARIMAX | 1.133 | Ensemble (top 3) | 1.348 | 1.573 |
| Store Item · store × item | store_item 3 / 5 | Prophet | 0.724 | Ensemble (top 3) | 1.049 | 1.157 |
| Store Item · store × item | store_item 3 / 7 | SARIMAX | 1.299 | Prophet | 0.661 | 2.336 |
| Store Item · store × item | store_item 3 / 8 | SARIMAX | 2.338 | Prophet | 1.034 | 3.140 |
| Store Item · store × item | store_item 3 / 9 | XGBoost | 0.871 | Prophet | 0.594 | 1.677 |
| Store Item · store × item | store_item 3 / 11 | SARIMAX | 1.972 | Prophet | 0.982 | 2.205 |
| Store Item · store × item | store_item 3 / 13 | SARIMAX | 1.094 | AutoETS | 2.149 | 2.328 |
| Store Item · store × item | store_item 3 / 15 | Random forest | 1.099 | Seasonal naive | 2.885 | 2.885 |
| Store Item · store × item | store_item 3 / 19 | Random forest | 1.438 | Ensemble (top 3) | 1.632 | 2.197 |
| Store Item · store × item | store_item 3 / 20 | XGBoost | 1.033 | Prophet | 0.814 | 1.843 |
| Store Item · store × item | store_item 3 / 21 | SARIMAX | 1.615 | Holt-Winters | 1.902 | 2.076 |
| Store Item · store × item | store_item 3 / 23 | Random forest | 1.204 | Ensemble (top 3) | 1.265 | 1.861 |
| Store Item · store × item | store_item 3 / 24 | Random forest | 1.375 | Theta | 2.053 | 2.325 |
| Store Item · store × item | store_item 3 / 27 | SARIMA | 1.454 | Prophet | 0.575 | 1.858 |
| Store Item · store × item | store_item 3 / 28 | SARIMAX | 2.464 | Prophet | 1.093 | 2.873 |
| Store Item · store × item | store_item 3 / 30 | Random forest | 1.207 | AutoETS | 1.782 | 1.999 |
| Store Item · store × item | store_item 3 / 33 | SARIMAX | 1.562 | Ensemble (top 3) | 1.842 | 2.295 |
| Store Item · store × item | store_item 3 / 35 | SARIMAX | 1.259 | Prophet | 0.644 | 2.492 |
| Store Item · store × item | store_item 3 / 36 | SARIMAX | 1.209 | Ensemble (top 3) | 1.439 | 1.883 |
| Store Item · store × item | store_item 3 / 38 | SARIMAX | 2.025 | Ensemble (top 3) | 1.657 | 2.667 |
| Store Item · store × item | store_item 3 / 41 | Random forest | 1.217 | Prophet | 0.628 | 1.684 |
| Store Item · store × item | store_item 3 / 44 | Random forest | 0.986 | Ensemble (top 3) | 0.913 | 2.267 |
| Store Item · store × item | store_item 3 / 45 | SARIMA | 1.998 | SARIMA | 1.998 | 2.539 |
| Store Item · store × item | store_item 3 / 48 | Random forest | 0.996 | Ensemble (top 3) | 1.281 | 1.780 |
| Store Item · store × item | store_item 3 / 50 | SARIMAX | 1.053 | Ensemble (top 3) | 1.283 | 2.303 |
| Store Item · store × item | store_item 4 / 4 | SARIMAX | 0.842 | Prophet | 0.937 | 1.091 |
| Store Item · store × item | store_item 4 / 6 | XGBoost | 0.845 | AutoETS | 1.619 | 2.116 |
| Store Item · store × item | store_item 4 / 8 | SARIMAX | 1.240 | Prophet | 0.704 | 2.057 |
| Store Item · store × item | store_item 4 / 18 | SARIMAX | 2.044 | Holt-Winters | 2.334 | 2.473 |
| Store Item · store × item | store_item 4 / 21 | Random forest | 1.108 | SARIMA | 1.765 | 2.198 |
| Store Item · store × item | store_item 4 / 22 | Random forest | 1.275 | Ensemble (top 3) | 0.835 | 1.772 |
| Store Item · store × item | store_item 4 / 24 | SARIMAX | 1.277 | Prophet | 0.674 | 2.429 |
| Store Item · store × item | store_item 4 / 27 | SARIMAX | 0.899 | SARIMA | 1.242 | 1.335 |
| Store Item · store × item | store_item 4 / 33 | SARIMA | 2.280 | SARIMA | 2.280 | 2.319 |
| Store Item · store × item | store_item 4 / 36 | Random forest | 1.013 | Ensemble (top 3) | 1.289 | 2.282 |
| Store Item · store × item | store_item 4 / 37 | SARIMA | 1.276 | Ensemble (top 3) | 0.885 | 1.443 |
| Store Item · store × item | store_item 4 / 38 | Random forest | 1.251 | Prophet | 0.914 | 2.397 |
| Store Item · store × item | store_item 4 / 42 | SARIMAX | 1.208 | Prophet | 0.850 | 1.747 |
| Store Item · store × item | store_item 4 / 44 | SARIMAX | 1.265 | SARIMA | 1.717 | 1.890 |
| Store Item · store × item | store_item 4 / 45 | SARIMAX | 1.928 | Prophet | 0.974 | 1.960 |
| Store Item · store × item | store_item 4 / 46 | SARIMAX | 1.110 | Ensemble (top 3) | 1.361 | 1.991 |
| Store Item · store × item | store_item 4 / 48 | Random forest | 1.156 | Prophet | 0.795 | 2.602 |
| Store Item · store × item | store_item 4 / 49 | SARIMAX | 1.119 | Prophet | 0.663 | 1.600 |
| Store Item · store × item | store_item 4 / 50 | SARIMAX | 2.173 | Prophet | 0.828 | 2.688 |
| Store Item · store × item | store_item 5 / 3 | SARIMAX | 0.751 | Prophet | 0.589 | 1.745 |
| Store Item · store × item | store_item 5 / 7 | SARIMAX | 1.816 | Prophet | 0.762 | 2.089 |
| Store Item · store × item | store_item 5 / 8 | Random forest | 1.472 | Prophet | 0.792 | 2.110 |
| Store Item · store × item | store_item 5 / 9 | Random forest | 1.145 | Theta | 1.657 | 2.224 |
| Store Item · store × item | store_item 5 / 13 | SARIMAX | 1.869 | Prophet | 0.977 | 2.545 |
| Store Item · store × item | store_item 5 / 14 | Random forest | 1.197 | Prophet | 0.709 | 2.067 |
| Store Item · store × item | store_item 5 / 16 | SARIMA | 1.312 | Ensemble (top 3) | 1.022 | 1.720 |
| Store Item · store × item | store_item 5 / 18 | SARIMA | 1.557 | SARIMA | 1.557 | 1.854 |
| Store Item · store × item | store_item 5 / 20 | SARIMAX | 1.196 | Ensemble (top 3) | 1.147 | 1.479 |
| Store Item · store × item | store_item 5 / 21 | SARIMAX | 1.096 | Prophet | 0.756 | 1.682 |
| Store Item · store × item | store_item 5 / 24 | SARIMAX | 1.195 | Prophet | 0.835 | 1.862 |
| Store Item · store × item | store_item 5 / 25 | SARIMAX | 1.470 | Prophet | 0.843 | 2.767 |
| Store Item · store × item | store_item 5 / 27 | SARIMAX | 0.800 | Prophet | 0.623 | 1.443 |
| Store Item · store × item | store_item 5 / 28 | Random forest | 1.263 | Prophet | 0.702 | 2.445 |
| Store Item · store × item | store_item 5 / 29 | Random forest | 1.040 | Ensemble (top 3) | 1.274 | 1.615 |
| Store Item · store × item | store_item 5 / 33 | SARIMA | 2.350 | SARIMA | 2.350 | 2.413 |
| Store Item · store × item | store_item 5 / 36 | SARIMAX | 1.134 | Ensemble (top 3) | 0.987 | 1.952 |
| Store Item · store × item | store_item 5 / 39 | SARIMAX | 1.031 | Ensemble (top 3) | 1.025 | 2.609 |
| Store Item · store × item | store_item 5 / 45 | SARIMA | 1.977 | Prophet | 0.734 | 1.866 |
| Store Item · store × item | store_item 5 / 50 | SARIMAX | 1.063 | Prophet | 0.899 | 1.546 |
| Store Item · store × item | store_item 6 / 1 | Random forest | 0.943 | Prophet | 0.754 | 1.363 |
| Store Item · store × item | store_item 6 / 3 | SARIMAX | 0.828 | Prophet | 0.821 | 1.480 |
| Store Item · store × item | store_item 6 / 4 | Random forest | 1.144 | Prophet | 0.750 | 1.585 |
| Store Item · store × item | store_item 6 / 10 | SARIMAX | 1.432 | AutoETS | 2.387 | 2.550 |
| Store Item · store × item | store_item 6 / 13 | XGBoost | 1.037 | Holt-Winters | 2.070 | 2.013 |
| Store Item · store × item | store_item 6 / 15 | XGBoost | 1.113 | Prophet | 0.890 | 1.817 |
| Store Item · store × item | store_item 6 / 19 | SARIMAX | 0.521 | Ensemble (top 3) | 0.585 | 0.995 |
| Store Item · store × item | store_item 6 / 23 | SARIMA | 0.810 | Ensemble (top 3) | 0.624 | 1.439 |
| Store Item · store × item | store_item 6 / 25 | SARIMA | 1.849 | Prophet | 0.904 | 2.335 |
| Store Item · store × item | store_item 6 / 27 | Random forest | 1.068 | Ensemble (top 3) | 1.056 | 1.334 |
| Store Item · store × item | store_item 6 / 29 | SARIMA | 1.484 | Prophet | 0.736 | 1.693 |
| Store Item · store × item | store_item 6 / 31 | SARIMAX | 1.086 | Prophet | 0.751 | 1.782 |
| Store Item · store × item | store_item 6 / 34 | SARIMAX | 0.894 | AutoETS | 1.486 | 1.681 |
| Store Item · store × item | store_item 6 / 37 | Random forest | 0.744 | Prophet | 0.669 | 1.163 |
| Store Item · store × item | store_item 6 / 39 | Random forest | 0.851 | Theta | 1.711 | 2.033 |
| Store Item · store × item | store_item 6 / 41 | Random forest | 0.938 | SARIMA | 1.186 | 0.962 |
| Store Item · store × item | store_item 6 / 43 | XGBoost | 1.121 | Prophet | 0.791 | 2.062 |
| Store Item · store × item | store_item 6 / 45 | SARIMA | 1.710 | Prophet | 0.767 | 1.778 |
| Store Item · store × item | store_item 6 / 48 | SARIMA | 1.666 | Ensemble (top 3) | 1.762 | 1.869 |
| Store Item · store × item | store_item 6 / 50 | SARIMAX | 1.710 | Prophet | 0.842 | 2.466 |
| Store Item · store × item | store_item 7 / 2 | SARIMAX | 1.186 | Prophet | 0.980 | 1.697 |
| Store Item · store × item | store_item 7 / 8 | SARIMAX | 1.175 | Prophet | 0.681 | 2.462 |
| Store Item · store × item | store_item 7 / 9 | KNN | 1.958 | Prophet | 0.810 | 1.955 |
| Store Item · store × item | store_item 7 / 11 | XGBoost | 1.203 | SARIMA | 2.010 | 2.377 |
| Store Item · store × item | store_item 7 / 13 | SARIMAX | 0.843 | SARIMA | 1.448 | 1.620 |
| Store Item · store × item | store_item 7 / 17 | Random forest | 1.165 | Prophet | 0.844 | 1.782 |
| Store Item · store × item | store_item 7 / 19 | Random forest | 1.032 | Holt-Winters | 1.832 | 2.007 |
| Store Item · store × item | store_item 7 / 20 | SARIMAX | 1.059 | Prophet | 0.768 | 2.178 |
| Store Item · store × item | store_item 7 / 21 | SARIMAX | 1.568 | Prophet | 0.578 | 2.047 |
| Store Item · store × item | store_item 7 / 22 | Random forest | 1.193 | SARIMA | 1.700 | 1.881 |
| Store Item · store × item | store_item 7 / 23 | Random forest | 0.772 | Prophet | 0.724 | 1.917 |
| Store Item · store × item | store_item 7 / 26 | Random forest | 1.140 | Holt-Winters | 1.462 | 1.446 |
| Store Item · store × item | store_item 7 / 36 | SARIMA | 1.829 | Prophet | 0.539 | 1.979 |
| Store Item · store × item | store_item 7 / 37 | SARIMAX | 0.747 | Prophet | 0.731 | 1.421 |
| Store Item · store × item | store_item 7 / 41 | SARIMAX | 1.008 | Prophet | 0.872 | 1.690 |
| Store Item · store × item | store_item 7 / 43 | SARIMA | 1.459 | AutoETS | 1.482 | 1.975 |
| Store Item · store × item | store_item 8 / 1 | SARIMAX | 0.868 | Prophet | 0.675 | 1.343 |
| Store Item · store × item | store_item 8 / 4 | Random forest | 1.018 | Ensemble (top 3) | 1.175 | 1.463 |
| Store Item · store × item | store_item 8 / 6 | SARIMAX | 1.929 | Prophet | 0.615 | 3.180 |
| Store Item · store × item | store_item 8 / 9 | XGBoost | 1.020 | Prophet | 0.767 | 2.443 |
| Store Item · store × item | store_item 8 / 11 | SARIMAX | 1.379 | Ensemble (top 3) | 1.512 | 2.461 |
| Store Item · store × item | store_item 8 / 14 | Random forest | 1.366 | Prophet | 0.829 | 2.113 |
| Store Item · store × item | store_item 8 / 16 | SARIMAX | 1.580 | Prophet | 0.589 | 2.152 |
| Store Item · store × item | store_item 8 / 18 | SARIMAX | 1.490 | Prophet | 0.763 | 2.716 |
| Store Item · store × item | store_item 8 / 22 | XGBoost | 1.105 | Prophet | 0.882 | 2.883 |
| Store Item · store × item | store_item 8 / 23 | Random forest | 0.977 | Prophet | 0.833 | 1.869 |
| Store Item · store × item | store_item 8 / 24 | SARIMA | 2.071 | Ensemble (top 3) | 1.583 | 2.008 |
| Store Item · store × item | store_item 8 / 25 | SARIMAX | 1.626 | Prophet | 0.940 | 2.991 |
| Store Item · store × item | store_item 8 / 27 | SARIMAX | 0.990 | Ensemble (top 3) | 1.000 | 1.154 |
| Store Item · store × item | store_item 8 / 28 | SARIMAX | 1.511 | Prophet | 0.934 | 3.025 |
| Store Item · store × item | store_item 8 / 32 | SARIMAX | 1.063 | Prophet | 0.705 | 1.837 |
| Store Item · store × item | store_item 8 / 36 | SARIMAX | 1.609 | Ensemble (top 3) | 1.955 | 2.759 |
| Store Item · store × item | store_item 8 / 38 | Random forest | 1.196 | Prophet | 0.814 | 2.401 |
| Store Item · store × item | store_item 8 / 41 | SARIMAX | 1.484 | Ensemble (top 3) | 1.334 | 2.175 |
| Store Item · store × item | store_item 8 / 44 | SARIMA | 1.729 | Theta | 1.770 | 2.006 |
| Store Item · store × item | store_item 8 / 45 | SARIMAX | 1.066 | Prophet | 0.710 | 2.210 |
| Store Item · store × item | store_item 8 / 46 | SARIMAX | 1.322 | Prophet | 0.714 | 2.189 |
| Store Item · store × item | store_item 8 / 47 | SARIMAX | 0.872 | Prophet | 0.708 | 1.590 |
| Store Item · store × item | store_item 8 / 50 | SARIMAX | 1.483 | Prophet | 0.837 | 2.571 |
| Store Item · store × item | store_item 9 / 2 | XGBoost | 0.967 | Ensemble (top 3) | 1.386 | 2.068 |
| Store Item · store × item | store_item 9 / 3 | XGBoost | 0.917 | Ensemble (top 3) | 1.614 | 1.637 |
| Store Item · store × item | store_item 9 / 6 | SARIMAX | 1.562 | Prophet | 0.768 | 1.824 |
| Store Item · store × item | store_item 9 / 7 | XGBoost | 1.162 | Ensemble (top 3) | 1.263 | 1.583 |
| Store Item · store × item | store_item 9 / 10 | Random forest | 0.947 | Theta | 1.756 | 2.203 |
| Store Item · store × item | store_item 9 / 11 | XGBoost | 0.909 | SARIMA | 2.162 | 2.370 |
| Store Item · store × item | store_item 9 / 12 | SARIMAX | 1.087 | Prophet | 0.834 | 1.521 |
| Store Item · store × item | store_item 9 / 18 | Random forest | 1.576 | Prophet | 1.075 | 2.296 |
| Store Item · store × item | store_item 9 / 20 | SARIMAX | 1.216 | Theta | 1.944 | 1.898 |
| Store Item · store × item | store_item 9 / 23 | SARIMAX | 1.117 | Ensemble (top 3) | 1.265 | 1.849 |
| Store Item · store × item | store_item 9 / 31 | Random forest | 1.151 | Prophet | 0.728 | 1.871 |
| Store Item · store × item | store_item 9 / 32 | SARIMAX | 1.508 | Prophet | 0.688 | 2.054 |
| Store Item · store × item | store_item 9 / 33 | SARIMAX | 1.909 | SARIMA | 2.224 | 2.441 |
| Store Item · store × item | store_item 9 / 36 | SARIMAX | 1.442 | Prophet | 0.701 | 2.745 |
| Store Item · store × item | store_item 9 / 37 | SARIMAX | 1.552 | Holt-Winters | 1.676 | 2.166 |
| Store Item · store × item | store_item 9 / 39 | Random forest | 1.121 | Prophet | 0.739 | 2.049 |
| Store Item · store × item | store_item 9 / 40 | Random forest | 1.199 | Ensemble (top 3) | 1.229 | 1.913 |
| Store Item · store × item | store_item 9 / 42 | Random forest | 1.196 | Ensemble (top 3) | 1.384 | 2.059 |
| Store Item · store × item | store_item 9 / 43 | Random forest | 1.172 | Ensemble (top 3) | 1.263 | 1.660 |
| Store Item · store × item | store_item 9 / 46 | Random forest | 1.100 | Prophet | 0.768 | 1.756 |
| Store Item · store × item | store_item 9 / 47 | SARIMA | 1.219 | SARIMA | 1.219 | 1.257 |
| Store Item · store × item | store_item 9 / 49 | SARIMA | 1.753 | Theta | 1.752 | 1.894 |
| Store Item · store × item | store_item 10 / 2 | XGBoost | 1.115 | Prophet | 0.825 | 2.565 |
| Store Item · store × item | store_item 10 / 5 | SARIMAX | 0.721 | Ensemble (top 3) | 0.949 | 1.023 |
| Store Item · store × item | store_item 10 / 14 | SARIMAX | 1.302 | Holt-Winters | 1.888 | 2.026 |
| Store Item · store × item | store_item 10 / 15 | Random forest | 1.337 | Prophet | 0.733 | 2.870 |
| Store Item · store × item | store_item 10 / 16 | SARIMAX | 1.086 | Ensemble (top 3) | 1.269 | 2.015 |
| Store Item · store × item | store_item 10 / 17 | Random forest | 1.101 | Ensemble (top 3) | 1.272 | 1.417 |
| Store Item · store × item | store_item 10 / 20 | SARIMA | 1.770 | AutoETS | 1.851 | 1.704 |
| Store Item · store × item | store_item 10 / 26 | SARIMAX | 1.323 | Prophet | 1.002 | 2.125 |
| Store Item · store × item | store_item 10 / 28 | SARIMAX | 1.237 | Prophet | 0.721 | 2.319 |
| Store Item · store × item | store_item 10 / 30 | XGBoost | 0.762 | Prophet | 0.562 | 1.711 |
| Store Item · store × item | store_item 10 / 32 | XGBoost | 0.958 | SARIMA | 2.017 | 2.322 |
| Store Item · store × item | store_item 10 / 34 | Random forest | 1.024 | SARIMA | 1.291 | 1.695 |
| Store Item · store × item | store_item 10 / 35 | SARIMAX | 1.476 | Prophet | 0.765 | 1.894 |
| Store Item · store × item | store_item 10 / 37 | SARIMAX | 0.695 | Prophet | 0.582 | 1.363 |
| Store Item · store × item | store_item 10 / 41 | SARIMAX | 0.617 | Prophet | 0.440 | 1.344 |
| Store Item · store × item | store_item 10 / 49 | SARIMAX | 0.988 | Ensemble (top 3) | 1.181 | 1.374 |
| Store Item · store × item | store_item 10 / 50 | Random forest | 1.076 | Prophet | 0.735 | 1.715 |

## Caveats

- One held-out window per series. The paired test treats series as independent, but stores, regions and totals from the same dataset overlap.
- v0.1 ran on 4-core Linux machines and v0.2 mostly on a Mac (Kaggle series on the same kind of Linux machines). Accuracy does not depend on the machine, apart from tiny numerical differences; run times do, so they are not compared.
- The DMart series were run on DMart totalled per day and category (`research/data/`), which gives exactly the same series as the raw POS file under both versions.
- 18 Favorita store × family series sell nothing in the test window (books, baby care and similar); both versions score MASE 0 there, and they count as ties.
