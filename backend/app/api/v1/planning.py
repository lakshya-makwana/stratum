from uuid import UUID

import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy import text

from app.analytics import optimization as opt
from app.analytics.risk import Risk, Simulation, monte_carlo
from app.api.v1.deps import ContextDep, require_origin
from app.core.errors import DomainError
from app.repositories import analysis, datasets

router = APIRouter(prefix="/datasets/{id}", dependencies=[Depends(require_origin)])


@router.post("/optimize/budget")
def budget(ctx: ContextDep, id: UUID, body: opt.Budget) -> opt.Plan:
    datasets.find(ctx.session, ctx.workspace.id, id)
    try:
        return opt.budget(body)
    except ValueError as exc:
        raise DomainError(422, "invalid_plan", str(exc)) from exc


@router.post("/optimize/workforce")
def workforce(ctx: ContextDep, id: UUID, body: opt.Staffing) -> opt.Plan:
    datasets.find(ctx.session, ctx.workspace.id, id)
    result = ctx.session.execute(
        text("""
        select occurred_on, entity, meta->>'worker' as worker, meta->>'skill' as skill,
        amount::float8, quantity::float8 from records where dataset_id=:id
        and kind='cost' and unit='day' and quantity>0 and meta->>'skill' is not null
        and meta->>'worker' is not null
    """),
        dict(id=id),
    )
    try:
        return opt.workforce(pd.DataFrame(result.all(), columns=list(result.keys())), body)
    except ValueError as exc:
        raise DomainError(422, "invalid_plan", str(exc)) from exc


@router.post("/risk/monte-carlo")
def risk(ctx: ContextDep, id: UUID, body: Simulation) -> Risk:
    df, _ = analysis.transactions(ctx.session, ctx.workspace.id, id)
    try:
        return monte_carlo(df, **body.model_dump())
    except ValueError as exc:
        raise DomainError(422, "invalid_history", str(exc)) from exc
