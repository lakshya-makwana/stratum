from __future__ import annotations

import pandas as pd
from pydantic import BaseModel, Field

from app.analytics import anomalies, forecasting
from app.core.errors import DomainError
from app.schemas.analysis import Kind
from app.schemas.predictions import Anomalies, Detector, Forecast, Interval

MAX_DAYS = 36525
HALF_WINDOW = 14


class ForecastQuery(BaseModel):
    target: Kind = "cost"
    category: str | None = None
    horizon: int | None = Field(default=None, ge=1, le=28)
    frequency: Interval = "daily"


class AnomalyQuery(BaseModel):
    detector: Detector | None = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


def unavailable(message: str) -> DomainError:
    return DomainError(422, "capability_unavailable", message)


def target_series(df: pd.DataFrame, q: ForecastQuery) -> pd.Series[float]:
    rows = df[df.kind == q.target]
    if q.category is not None:
        rows = rows[rows.category == q.category]
    if rows.empty:
        raise unavailable("Add records for this target or select a different series.")
    daily = rows.groupby("occurred_on").amount.sum().sort_index()
    days = (daily.index[-1] - daily.index[0]).days
    if days < forecasting.MIN_DAYS:
        raise unavailable(
            f"Forecasting needs 56 days of target history. This series spans {days} days."
        )
    if days > MAX_DAYS:
        raise unavailable("Choose a dataset with at most 100 years of history.")
    values = daily.asfreq("D", fill_value=0.0)
    if q.frequency == "daily":
        return values
    # Check sparsity on the initial training window alone, before seeing validation dates.
    initial = values.iloc[:28]
    if (
        days < forecasting.SHORT_HISTORY
        and initial.ne(0).sum() > HALF_WINDOW
        and initial.nunique() > 1
    ):
        raise unavailable(
            "Use daily totals. Weekly totals need 120 days or unstable daily history."
        )
    # Keep complete seven-day periods ending on the latest observation.
    return (
        values.iloc[len(values) % 7 :]
        .resample("7D", origin="start", label="left")
        .sum()
        .shift(freq="6D")
    )


def project(df: pd.DataFrame, currency: str, q: ForecastQuery) -> Forecast:
    values = target_series(df, q)
    daily = q.frequency == "daily"
    horizon = q.horizon or (14 if daily else 2)
    minimum = 28 if daily else 4
    if len(values) < minimum + horizon:
        raise unavailable(
            f"This horizon needs {minimum + horizon} {q.frequency} observations. "
            "Choose a shorter horizon or add history."
        )
    return forecasting.forecast(values, horizon, frequency=q.frequency, currency=currency)


def review(df: pd.DataFrame, currency: str, q: AnomalyQuery) -> Anomalies:
    result = anomalies.detect(df, currency=currency, **q.model_dump())
    if not result.eligible:
        raise unavailable("Anomaly detection needs at least 14 records in one entity and category.")
    return result
