from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.analytics import anomalies as a
from app.analytics import forecasting as f
from app.core.errors import DomainError
from app.schemas.predictions import ComparisonRow
from app.services.predictions import ForecastQuery, project, target_series


def observations(values: list[float]) -> pd.Series[float]:
    return pd.Series(values, index=pd.date_range("2025-01-01", periods=len(values)), dtype=float)


def test_folds_exclude_all_future_observations() -> None:
    series = observations(list(range(200)))
    splits = list(f.windows(series, 14))
    assert len(splits) == 8
    for i, (train, actual) in enumerate(splits):
        assert len(train) == 88 + i * 14 and len(actual) == 14
        assert train.index[-1] < actual.index[0]
        assert train.equals(series.iloc[: len(train)])
    changed = series.copy()
    changed.iloc[-14:] += 1000
    for data in (series, changed):
        result = f.validate("naive", f.naive, list(f.windows(data, 14)))
        last = data.iloc[-14:].to_numpy() - result.residuals[-1]
        assert np.all(last == 185)


def test_metrics_use_fold_training_scale_and_handle_zeroes() -> None:
    train = observations([2, 4, 6])
    score = f.errors(train, observations([4, 10]), np.array([-2.0, 4.0]))
    assert score.mae == 3 and score.mase == 1.5
    assert score.rmse == pytest.approx(10**0.5) and score.mape == 45
    zero = f.errors(train, observations([0, 10]), np.array([-6.0, 4.0]))
    assert zero.mape is None and zero.mase == 2.5
    interval = f.estimates(
        pd.date_range("2025-01-01", periods=2), np.array([10.0, 20.0]), np.tile([-1.0, 4.0], (5, 1))
    )
    assert interval[0].upper == 9 and interval[1].lower == 24


def test_naive_wins_ties_missing_scale_and_failed_mase_gate() -> None:
    base = ComparisonRow(model="naive", mae=2, rmse=3, mase=1, mape=None, folds=[])
    for scale in [1, 1.1, None]:
        assert (
            f.choose([base, base.model_copy(update=dict(model="other", mae=1, mase=scale))])
            == "naive"
        )
    report = f.forecast(observations([5] * 57))
    assert report.chosen == "naive" and report.models[0].mase is None
    assert report.verdict == "No model improved on the naive baseline."
    assert "pooled" in report.interval_method and report.forecast[0].lower == 5
    with pytest.raises(ValueError, match="Insufficient"):
        f.forecast(observations([1, 2, 3]))


def test_reproducible_forecast_and_seasonality() -> None:
    series = observations([1, 5, 8, 2, 9, 2, 3] * 24)
    result = f.forecast(series, seed=17)
    assert result == f.forecast(series, seed=17)
    assert result.chosen != "naive" and len(result.models) == 5
    assert result.forecast[0].day > result.history[-1].day
    assert "seasonal_naive" not in f.predictors("weekly", 103, 17)
    assert "seasonal_naive" in f.predictors("weekly", 104, 17)


def test_weekly_aggregation_uses_complete_weeks_and_requires_history() -> None:
    df = pd.DataFrame(
        dict(
            occurred_on=pd.date_range("2024-01-01", periods=60),
            kind="cost",
            amount=np.arange(1.0, 61.0),
        )
    )
    q = ForecastQuery(frequency="weekly")
    with pytest.raises(DomainError, match="daily totals"):
        target_series(df, q)
    sparse = df.iloc[[0, -1]]
    series = target_series(sparse, q)
    assert (
        len(series) == 8 and series.iloc[-1] == 60 and series.index[-1] == df.occurred_on.iloc[-1]
    )
    with pytest.raises(DomainError, match="shorter horizon"):
        project(sparse, "INR", ForecastQuery(frequency="weekly", horizon=10))


def test_groups_zscore_reasons_and_zero_mad() -> None:
    df = pd.DataFrame(
        dict(
            occurred_on=pd.date_range("2024-01-01", periods=16),
            amount=[9.0, 10.0, 11.0] * 4 + [9.0, 11.0, 100.0, 120.0],
            quantity=None,
            unit=None,
            category="Labour",
            entity=["North"] * 15 + ["South"],
            kind="cost",
            ref=list(map(str, range(16))),
        )
    )
    scores = a.robust_zscore(df)
    assert len(scores) == 15 and scores.zscore.iloc[-1] == pytest.approx(60.705)
    result = a.detect(df, seed=77, detector="robust_zscore")
    assert result == a.detect(df, seed=77, detector="robust_zscore")
    assert result.total == 1 and result.flags[0].ref == "14"
    assert "10.00× the median of 10.00 for North / Labour" in result.flags[0].reason
    assert a.robust_zscore(df.assign(amount=1.0)).zscore.isna().all()
    assert not a.detect(df.head(10)).eligible


def test_prediction_endpoints_are_scoped_and_filtered(client: TestClient) -> None:
    credentials = dict(email="forecast@example.com", password="synthetic-password")
    client.post("/api/v1/auth/register", json=credentials)
    dataset = client.post("/api/v1/datasets/synthetic").json()
    assert dataset["revenue_categories"] == ["Client Payment"]
    path = "/api/v1/datasets/" + dataset["id"]
    result = client.get(path + "/forecast?category=Labour&horizon=7").json()
    assert len(result["forecast"]) == 7 and len(result["models"]) == 5
    assert (
        client.get(
            path + "/forecast?target=revenue&category=Client%20Payment&frequency=weekly"
        ).status_code
        == 200
    )
    assert client.get(path + "/forecast?category=absent").status_code == 422
    assert client.get(path + "/forecast?horizon=0").status_code == 422
    first = client.get(path + "/anomalies?detector=isolation_forest&limit=2").json()
    assert first["total"] > 2 and len(first["flags"]) == 2
    assert all("isolation_forest" in item["detectors"] for item in first["flags"])
    second = client.get(path + "/anomalies?detector=isolation_forest&limit=1&offset=1").json()
    assert second["flags"][0] == first["flags"][1]
    client.post("/api/v1/auth/register", json={**credentials, "email": "another@example.com"})
    for suffix in ["/forecast", "/anomalies"]:
        assert client.get(path + suffix).status_code == 404


def test_insufficient_history_has_actionable_error(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register", json=dict(email="tiny@example.com", password="synthetic-password")
    )
    d = client.post(
        "/api/v1/datasets",
        files={"file": ("test.csv", b"Date,Cost\n2024-01-01,10")},
        data=dict(name="Tiny", mapping=json.dumps(dict(occurred_on="Date", amount="Cost"))),
    ).json()
    for section, needed in [("forecast", "56 days"), ("anomalies", "14 records")]:
        response = client.get("/api/v1/datasets/" + d["id"] + "/" + section)
        assert response.status_code == 422
        error = response.json()["error"]
        assert error["code"] == "capability_unavailable" and needed in error["message"]
