from datetime import date
from uuid import UUID

import pandas as pd
from pydantic import BaseModel

from app.analytics import diagnosis, overview
from app.analytics.cost_control import cost_control
from app.api.v1.deps import WorkspaceContext
from app.core.errors import DomainError
from app.repositories import analysis
from app.schemas.analysis import (
    Control,
    Dimension,
    Frequency,
    Kind,
    Overview,
    Pareto,
    Period,
    Variance,
)


class Selection(BaseModel):
    start: date | None = None
    end: date | None = None
    kind: Kind | None = None
    by: Dimension = "category"


class Trend(Selection):
    freq: Frequency = "monthly"


class Comparison(Selection):
    start_a: date
    end_a: date


def period(df: pd.DataFrame, start: date | None, end: date | None) -> Period:
    lo, hi = df.occurred_on.min().date(), df.occurred_on.max().date()
    a, b = start or lo, end or hi
    if not lo <= a <= b <= hi:
        raise DomainError(
            422, "invalid_period", f"Choose an ordered date range within {lo} – {hi}."
        )
    return Period(start=a, end=b)


def selected(df: pd.DataFrame, q: Selection) -> Kind:
    kind: Kind = q.kind or ("cost" if df.kind.eq("cost").any() else "revenue")
    if not df.kind.eq(kind).any():
        raise DomainError(422, "capability_unavailable", f"Add {kind} records to analyse {kind}.")
    return kind


def summary(ctx: WorkspaceContext, id: UUID, q: Trend) -> Overview:
    df, currency = analysis.records(ctx.session, ctx.workspace.id, id)
    window = period(df, q.start, q.end)
    kind = selected(df, q)
    rows = overview.within(df, window)
    subset = rows[rows.kind == kind]
    return Overview(
        currency=currency,
        period=window,
        count=int(rows.record_count.sum()),
        kind=kind,
        totals=overview.kpis(df, window),
        costs=overview.time_series(df, q.freq, "cost", window),
        revenues=overview.time_series(df, q.freq, "revenue", window),
        categories=overview.breakdown(subset, "category"),
        entities=overview.breakdown(subset, "entity"),
    )


def ranked(ctx: WorkspaceContext, id: UUID, q: Selection) -> Pareto:
    df, currency = analysis.records(ctx.session, ctx.workspace.id, id)
    rows = overview.within(df, period(df, q.start, q.end))
    items = diagnosis.pareto(rows, q.by, selected(df, q))
    return Pareto(currency=currency, items=items, findings=diagnosis.concentration(items))


def compare(ctx: WorkspaceContext, id: UUID, q: Comparison) -> Variance:
    df, currency = analysis.records(ctx.session, ctx.workspace.id, id)
    a = period(df, q.start_a, q.end_a)
    b = period(df, q.start, q.end)
    kind = selected(df, q)
    result = diagnosis.variance_bridge(df[df.kind == kind], a, b, q.by)
    return Variance(
        currency=currency,
        period_a=a,
        period_b=b,
        movement=result,
        profit=diagnosis.profit_bridge(df, a, b),
        findings=diagnosis.movement_finding(result, kind),
    )


def control(ctx: WorkspaceContext, id: UUID, as_of: date | None, tolerance: float) -> Control:
    df, currency = analysis.records(ctx.session, ctx.workspace.id, id)
    plans, snapshots = analysis.plans(ctx.session, ctx.workspace.id, id)
    if plans.empty or snapshots.empty:
        raise DomainError(
            422, "capability_unavailable", "Add project budgets and progress snapshots."
        )
    cutoff = period(df, None, as_of).end
    return Control(
        currency=currency,
        as_of=cutoff,
        tolerance=tolerance,
        sites=cost_control(df, plans, snapshots, cutoff, tolerance),
        limitation="Completion is estimated. Projections assume unchanged efficiency.",
    )
