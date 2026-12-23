from datetime import date
from typing import Literal

from pydantic import BaseModel, field_serializer

from app.schemas.analysis import Point

type Interval = Literal["daily", "weekly"]
type Detector = Literal["robust_zscore", "isolation_forest"]


class ForecastErrors(BaseModel):
    mae: float
    rmse: float
    mase: float | None
    mape: float | None

    @field_serializer("mae", "rmse", when_used="json")
    def money(self, value: float) -> float:
        return round(value, 2)


class Fold(ForecastErrors):
    train_end: date
    start: date
    end: date


class ComparisonRow(ForecastErrors):
    model: str
    folds: list[Fold]


class Estimate(Point):
    lower: float
    upper: float


class Forecast(BaseModel):
    currency: str
    frequency: Interval
    chosen: str
    verdict: str
    interval_method: str
    history: list[Point]
    forecast: list[Estimate]
    models: list[ComparisonRow]


class Flag(BaseModel):
    ref: str
    occurred_on: date
    entity: str
    category: str
    kind: str
    amount: float
    quantity: float | None
    unit: str | None
    median: float
    group_size: int
    zscore: float | None
    forest_score: float
    detectors: list[Detector]
    score: float
    reason: str


class Anomalies(BaseModel):
    currency: str
    eligible: int
    total: int
    flags: list[Flag]
