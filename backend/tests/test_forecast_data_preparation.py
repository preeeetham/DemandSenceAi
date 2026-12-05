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


def test_single_target_returns_typo_date_warning(client):
    tc, uploads = client
    name = _write_csv_with_typo_date(uploads)
    res = tc.post("/forecast", json={
        "filename": name, "date_col": "date", "target_col": "sales", "forecast_horizon": 7,
    })
    assert res.status_code == 200, res.text
    body = res.json()
    _assert_typo_warning(body["data_preparation"])
    # The other faults handled along the way are reported too.
    assert body["data_preparation"]["steps"]
    json.dumps(body["data_preparation"], allow_nan=False)


def test_multi_target_and_group_return_data_preparation(client):
    tc, uploads = client
    name = _write_csv_with_typo_date(uploads)

    res = tc.post("/forecast", json={
        "filename": name, "date_col": "date", "target_cols": ["sales", "returns"], "forecast_horizon": 7,
    })
    assert res.status_code == 200, res.text
    for target in ("sales", "returns"):
        _assert_typo_warning(res.json()["targets"][target]["data_preparation"])

    res = tc.post("/forecast", json={
        "filename": name, "date_col": "date", "target_col": "sales", "forecast_horizon": 7,
        "group_col": "store", "group_value": "A",
    })
    assert res.status_code == 200, res.text
    _assert_typo_warning(res.json()["data_preparation"])


def test_feature_cols_do_not_leak_dataframes(client):
    tc, uploads = client
    name = _write_csv_with_typo_date(uploads)
    res = tc.post("/forecast", json={
        "filename": name, "date_col": "date", "target_col": "sales", "forecast_horizon": 7,
        "feature_cols": ["returns"],
    })
    assert res.status_code == 200, res.text
    prep = res.json()["data_preparation"]
    assert set(prep) == set(forecast_router._PREP_REPORT_KEYS)
