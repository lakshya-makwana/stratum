from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.analysis import Period

type Percent = Annotated[float, Field(ge=-100, le=10000, allow_inf_nan=False)]


class Assumptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start: date | None = None
    end: date | None = None
    horizon_days: int = Field(default=365, ge=1, le=36500)
    price_change_pct: Percent = 0
    volume_change_pct: Percent = 0
    category_cost_change_pct: dict[str, Percent] = Field(default_factory=dict)
    fixed_cost_delta: float = Field(default=0, allow_inf_nan=False, ge=-1e15, le=1e15)


class SaveScenario(Assumptions):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class Statement(BaseModel):
    revenue: float | None
    variable_cost: float | None
    fixed_cost: float | None
    total_cost: float | None
    profit: float | None
    margin: float | None


class Impact(BaseModel):
    label: str
    down: float
    up: float


class ScenarioResult(BaseModel):
    period: Period
    horizon_days: int
    currency: str
    baseline: Statement
    scenario: Statement
    delta: Statement
    sensitivity: list[Impact]
    measure: Literal["profit", "total_cost", "revenue"]
    fixed_categories: list[str]


class ScenarioSnapshot(BaseModel):
    name: str
    assumptions: Assumptions
    result: ScenarioResult


class SavedScenario(ScenarioSnapshot):
    id: UUID
    created_at: datetime


class SavedList(BaseModel):
    items: list[SavedScenario]
    total: int
