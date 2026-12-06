"""POST /forecast returns preprocess()'s warnings in a JSON-safe
`data_preparation` block, for single-target, multi-target and group runs.

Model training is replaced by the near-instant fake registry (conftest's
fake_fast_registry), so these tests exercise the router + preprocessing
only and stay fast."""
import json

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import forecast as forecast_router
from services import model_runner


@pytest.fixture
def client(tmp_path, monkeypatch, fake_fast_registry):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    monkeypatch.setattr(forecast_router, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(forecast_router, "PROCESSED_DIR", tmp_path)
    monkeypatch.setattr(forecast_router.session_store, "save", lambda *a, **k: None)

    real_run_all = model_runner.run_all_models

    def fake_run_all(series, forecast_horizon, models=None, **kwargs):
        return real_run_all(series, forecast_horizon, models=fake_fast_registry, _force_threads=True)

    monkeypatch.setattr(forecast_router, "run_all_models", fake_run_all)
    # Only the forecast router: importing main.py would also load the chat
    # router, which needs a GEMINI_API_KEY, and warm up the model process pool.
    app = FastAPI()
    app.include_router(forecast_router.router)
    return TestClient(app), uploads


def _write_csv_with_typo_date(uploads, name="typo.csv"):
    """120 days of two stores' sales, plus one row dated 2032 (a typo for 2023)."""
    rng = np.random.RandomState(0)
    dates = pd.date_range("2023-01-01", periods=120, freq="D")
    rows = [
        {"date": d.strftime("%Y-%m-%d"), "store": store, "sales": float(100 + 10 * np.sin(i / 3) + rng.randn()),
         "returns": float(5 + rng.rand())}
        for i, d in enumerate(dates) for store in ("A", "B")
    ]
    rows.append({"date": "2032-03-15", "store": "A", "sales": 104.0, "returns": 5.0})
    pd.DataFrame(rows).to_csv(uploads / name, index=False)
    return name


def _assert_typo_warning(prep):
    assert isinstance(prep, dict)
    assert any("2032-03-15" in w and "excluded" in w for w in prep["warnings"]), prep["warnings"]
    assert prep["date_range"]["start"] == "2023-01-01"
    assert prep["date_range"]["end"] == "2023-04-30"
    assert prep["inferred_frequency"] == "D"
    assert prep["metric_kind"] == "flow"
    assert "exog_df" not in prep and "exog_meta" not in prep


def _post(tc, record_property, label, payload):
    """POST /forecast and record the request and the returned data_preparation
    block(s), so benchmarks/data_preparation_results.py can save them."""
    res = tc.post("/forecast", json=payload)
    assert res.status_code == 200, res.text
    body = res.json()
    prep = (
        {t: r.get("data_preparation") for t, r in body["targets"].items()}
        if "targets" in body else body["data_preparation"]
    )
    record_property(f"{label} request", json.dumps(payload))
    record_property(f"{label} data_preparation", json.dumps(prep, allow_nan=False))
    return body


def test_single_target_returns_typo_date_warning(client, record_property):
    """A typo date far outside the data is excluded and reported to the client.

    Input: 241 rows: 120 days (2023-01-01 to 2023-04-30) of sales for two
    stores, plus one row dated 2032-03-15 (a typo for 2023). Single target
    `sales`, horizon 7.
    Expected: HTTP 200; data_preparation.warnings names 2032-03-15 as excluded;
    date_range is 2023-01-01 to 2023-04-30; inferred_frequency D; metric_kind
    flow; steps present; the block serialises as strict JSON (no NaN/inf)."""
    tc, uploads = client
    name = _write_csv_with_typo_date(uploads)
    body = _post(tc, record_property, "single target", {
        "filename": name, "date_col": "date", "target_col": "sales", "forecast_horizon": 7,
    })
    _assert_typo_warning(body["data_preparation"])
    # The other faults handled along the way are reported too.
    assert body["data_preparation"]["steps"]
    json.dumps(body["data_preparation"], allow_nan=False)


def test_multi_target_and_group_return_data_preparation(client, record_property):
    """Multi-target and group forecasts carry the same warning.

    Input: the same 241-row file. (a) target_cols [sales, returns];
    (b) target_col sales filtered to group store = A, the store with the typo row.
    Expected: HTTP 200 for both; each target under `targets` has its own
    data_preparation with the 2032-03-15 exclusion warning; the group forecast's
    data_preparation has it too, with the same date range, frequency and kind."""
    tc, uploads = client
    name = _write_csv_with_typo_date(uploads)

    body = _post(tc, record_property, "multi target", {
        "filename": name, "date_col": "date", "target_cols": ["sales", "returns"], "forecast_horizon": 7,
    })
    for target in ("sales", "returns"):
        _assert_typo_warning(body["targets"][target]["data_preparation"])

    body = _post(tc, record_property, "group store=A", {
        "filename": name, "date_col": "date", "target_col": "sales", "forecast_horizon": 7,
        "group_col": "store", "group_value": "A",
    })
    _assert_typo_warning(body["data_preparation"])


def test_feature_cols_do_not_leak_dataframes(client, record_property):
    """External drivers do not leak backend-only objects into the response.

    Input: the same 241-row file, target sales, with feature_cols [returns], so
    preprocess() builds exog_df (a DataFrame) and exog_meta.
    Expected: HTTP 200; data_preparation holds exactly the allow-listed keys
    (warnings, steps, inferred_frequency, metric_kind, date_range,
    original_rows, final_rows) and no exog_df or exog_meta."""
    tc, uploads = client
    name = _write_csv_with_typo_date(uploads)
    body = _post(tc, record_property, "with feature_cols", {
        "filename": name, "date_col": "date", "target_col": "sales", "forecast_horizon": 7,
        "feature_cols": ["returns"],
    })
    prep = body["data_preparation"]
    assert set(prep) == set(forecast_router._PREP_REPORT_KEYS)
