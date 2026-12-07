# Data preparation warnings in the app: manual check

Checks that a warning produced while the history is prepared reaches the user in the app, not only the server log.

- **Date:** 2026-12-05
- **Code:** commit `632dd15` on `feature/forecast-data-preparation`
- **Setup:** backend (FastAPI, uvicorn) and frontend (Vite dev server) run locally; all 15 real models trained. The chat key was a placeholder, so the Assistant was not used.
- **Input:** [`ui_check_input.csv`](ui_check_input.csv), 401 rows: 400 daily values of `Units_Sold` from 2024-01-01 to 2025-02-03 (weekly pattern plus a slight upward trend), plus one row dated **2034-02-05**, a typo far outside the rest of the data. In the check, the file was built in the browser; this copy was regenerated afterwards with the same formula.
- **Steps:** New forecast → upload → columns as detected (`Date`, `Units_Sold`), horizon 30, no grouping, no holiday calendar → Run forecast.

## Expected

1. The 2034-02-05 row is excluded, and the forecast is trained on 2024-01-01 to 2025-02-03 only.
2. The exclusion warning is shown on the Review step.
3. The dashboard lists it under *Needs attention* and summarises it in *Run details*.

## Result: passed

Run time 9.1 s; 16 of 16 models trained; SARIMA selected (MASE 0.722).

**Review step.** A *Data checks* panel appeared below *Forecast complete*. Its badge read "1 to review", and it showed one warning:

> 1 row(s) dated 2034-02-05 were excluded: they lie far outside the rest of the data (2024-01-01 – 2025-02-03), separated by a long gap; they look like test entries or typos.

Below the warning: History used Jan 1, 2024 – Feb 3, 2025 · Frequency Daily · Target treated as an amount (rows on the same date are added up) · Rows 401 uploaded → 400 periods.

![Review step with the Data checks panel](images/review_step_data_checks.jpg)

**Dashboard.** *Needs attention* (1) showed "Data check: history corrected" with the same warning. *Run details* showed History used Jan 1, 2024 – Feb 3, 2025 and Data checks "1 correction made". The forecast period started Feb 4, 2025, the day after the last real date, not after 2034.

![Dashboard: Needs attention and Run details](images/dashboard_needs_attention.jpg)
