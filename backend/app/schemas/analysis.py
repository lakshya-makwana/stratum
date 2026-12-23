from datetime import date
from typing import Literal

from pydantic import BaseModel, model_validator

type Dimension = Literal["category", "entity"]
type Kind = Literal["cost", "revenue"]
type Frequency = Literal["daily", "weekly", "monthly"]


class Period(BaseModel):
    start: date
    end: date

    @model_validator(mode="after")
    def ordered(self) -> "Period":
        if self.end < self.start:
            raise ValueError("End precedes start")
        return self


class Metrics(BaseModel):
    cost: float | None
    revenue: float | None
    profit: float | None
    margin: float | None


class Totals(BaseModel):
    current: Metrics
    previous: Metrics | None
    change: Metrics | None
    previous_period: Period | None


class Point(BaseModel):
    day: date
    amount: float


class Item(BaseModel):
    label: str
    amount: float


class Overview(BaseModel):
    currency: str
    period: Period
    count: int
    totals: Totals
    costs: list[Point]
    revenues: list[Point]
    categories: list[Item]
    entities: list[Item]
    kind: Kind


class Finding(BaseModel):
    label: str
    evidence: dict[str, float]
    method: str
    limitation: str


class Ranked(Item):
    share: float
    cumulative: float
    vital: bool


class Pareto(BaseModel):
    currency: str
    items: list[Ranked]
    findings: list[Finding]


class Contribution(BaseModel):
    label: str
    before: float
    after: float
    change: float


class Bridge(BaseModel):
    before: float
    after: float
    change: float
    items: list[Contribution]


class Variance(BaseModel):
    currency: str
    period_a: Period
    period_b: Period
    movement: Bridge
    profit: Bridge | None
    findings: list[Finding]


class Site(BaseModel):
    entity: str
    snapshot: date | None
    percent_complete: float | None
    budget: float
    actual: float
    ev: float | None
    cpi: float | None
    eac: float | None
    vac: float | None
    status: Literal["overrun", "at_risk", "on_budget", "unavailable"]
    contract: float | None
    receipts: float | None
    projected_margin: float | None


class Control(BaseModel):
    currency: str
    as_of: date
    tolerance: float
    sites: list[Site]
    limitation: str
