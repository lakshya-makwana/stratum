from uuid import UUID

from app.analytics import scenarios
from app.api.v1.deps import WorkspaceContext
from app.core.errors import DomainError
from app.repositories import datasets
from app.repositories import scenarios as repository
from app.schemas.analysis import Period
from app.schemas.scenarios import (
    Assumptions,
    SavedScenario,
    SaveScenario,
    ScenarioResult,
    ScenarioSnapshot,
)


def simulate(ctx: WorkspaceContext, id: UUID, a: Assumptions) -> ScenarioResult:
    dataset = datasets.find(ctx.session, ctx.workspace.id, id)
    first, last = dataset["date_min"], dataset["date_max"]
    start, end = a.start or first, a.end or last
    if not first <= start <= end <= last:
        raise DomainError(
            422, "invalid_period", f"Choose dates between {first} and {last}, in order."
        )
    period = Period(start=start, end=end)
    settings = dataset["categories"]
    revenue = bool(dataset["capabilities"]["has_revenue"])
    if not revenue and (a.price_change_pct or a.volume_change_pct):
        raise DomainError(422, "capability_unavailable", "Add revenue to model price or volume.")
    if not settings and a.fixed_cost_delta:
        raise DomainError(422, "capability_unavailable", "Add cost data to change fixed costs.")
    if a.category_cost_change_pct.keys() - settings.keys():
        raise DomainError(422, "invalid_category", "Choose only cost categories in this dataset.")
    df = repository.amounts(ctx.session, ctx.workspace.id, id, period)
    if df.empty:
        raise DomainError(422, "empty_period", "No records in this period. Choose different dates.")
    base = scenarios.baseline(df, period, a.horizon_days, settings, revenue)
    currency = dataset["mapping"]["currency"] if dataset["source"] == "public" else "INR"
    try:
        return scenarios.simulate(base, a, period, currency)
    except ValueError as exc:
        raise DomainError(422, "invalid_assumption", str(exc)) from exc


def save(ctx: WorkspaceContext, id: UUID, body: SaveScenario) -> SavedScenario:
    a = Assumptions.model_validate(body.model_dump(exclude={"name"}))
    snapshot = ScenarioSnapshot(name=body.name, assumptions=a, result=simulate(ctx, id, a))
    return repository.insert(ctx.session, ctx.workspace.id, id, snapshot)
