from dataclasses import dataclass

import pandas as pd

from app.schemas.analysis import Period
from app.schemas.scenarios import Assumptions, Impact, ScenarioResult, Statement


@dataclass(frozen=True)
class Baseline:
    revenue: float | None
    variable: dict[str, float]
    fixed: dict[str, float]
    has_costs: bool


def baseline(
    df: pd.DataFrame, period: Period, horizon_days: int, settings: dict[str, str], has_revenue: bool
) -> Baseline:
    """Scale the period's aggregated amounts by inclusive calendar days."""
    scale = horizon_days / ((period.end - period.start).days + 1)
    revenue = float(df.loc[df.kind == "revenue", "amount"].sum()) * scale if has_revenue else None
    costs = df[df.kind == "cost"].groupby("category").amount.sum() * scale
    variable: dict[str, float] = {}
    fixed: dict[str, float] = {}
    for category, value in costs.items():
        key = str(category)
        groups = fixed if settings.get(key) == "fixed" else variable
        groups[key] = float(value)
    return Baseline(revenue, variable, fixed, bool(settings or variable or fixed))


def calculate(base: Baseline, a: Assumptions) -> Baseline:
    volume = 1 + a.volume_change_pct / 100
    price = 1 + a.price_change_pct / 100

    def adjusted(costs: dict[str, float], factor: float) -> dict[str, float]:
        return {
            name: amount * factor * (1 + a.category_cost_change_pct.get(name, 0) / 100)
            for name, amount in costs.items()
        }

    return Baseline(
        None if base.revenue is None else base.revenue * volume * price,
        adjusted(base.variable, volume),
        adjusted(base.fixed, 1),
        base.has_costs,
    )


def money(value: float | None) -> float | None:
    return None if value is None else round(value, 2)


def statement(base: Baseline, fixed_delta: float = 0) -> Statement:
    variable = sum(base.variable.values()) if base.has_costs else None
    fixed = sum(base.fixed.values()) + fixed_delta if base.has_costs else None
    cost = variable + fixed if variable is not None and fixed is not None else None
    revenue = base.revenue
    profit = revenue - cost if revenue is not None and cost is not None else None
    margin = 100 * profit / revenue if revenue and profit is not None else None
    return Statement(
        revenue=money(revenue),
        variable_cost=money(variable),
        fixed_cost=money(fixed),
        total_cost=money(cost),
        profit=money(profit),
        margin=money(margin),
    )


def compare(results: list[Statement], baseline: Statement) -> list[Statement]:
    """Keep unavailable metrics absent and show margin changes in percentage points."""
    before = baseline.model_dump()
    return [
        Statement.model_validate(
            {
                key: money(value - before[key])
                if value is not None and before[key] is not None
                else None
                for key, value in result.model_dump().items()
            }
        )
        for result in results
    ]


def sensitivity(base: Baseline, assumptions: Assumptions, swing: float = 0.10) -> list[Impact]:
    """With independent inputs the one-factor effects are linear at the modeled values."""
    model = calculate(base, assumptions)
    effects: list[tuple[str, float]] = []
    if model.revenue is not None:
        effects.extend(
            [("Price", model.revenue), ("Volume", model.revenue - sum(model.variable.values()))]
        )
    sign = 1 if model.revenue is None else -1
    for costs in (model.variable, model.fixed):
        effects.extend((name + " cost", sign * amount) for name, amount in costs.items())
    if model.has_costs:
        fixed = sum(model.fixed.values()) + assumptions.fixed_cost_delta
        effects.append(("Fixed cost total", sign * fixed))
    effects.sort(key=lambda item: abs(item[1]), reverse=True)
    return [
        Impact(label=name, down=round(-value * swing, 2), up=round(value * swing, 2))
        for name, value in effects
    ]


def simulate(base: Baseline, a: Assumptions, period: Period, currency: str) -> ScenarioResult:
    before = statement(base)
    after = statement(calculate(base, a), a.fixed_cost_delta)
    if after.fixed_cost is not None and after.fixed_cost < 0:
        raise ValueError("Reduce the fixed cost cut. Total fixed costs cannot be negative.")
    return ScenarioResult(
        period=period,
        horizon_days=a.horizon_days,
        currency=currency,
        baseline=before,
        scenario=after,
        delta=compare([after], before)[0],
        sensitivity=sensitivity(base, a),
        measure="total_cost" if base.revenue is None else "profit" if base.has_costs else "revenue",
        fixed_categories=sorted(base.fixed),
    )
