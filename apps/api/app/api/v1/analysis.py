from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api.v1.deps import ContextDep
from app.repositories import analysis as repository
from app.schemas.analysis import Control, Overview, Pareto, Variance
from app.schemas.predictions import Anomalies, Forecast
from app.services import analysis, predictions

router = APIRouter(prefix="/datasets/{id}")


@router.get("/overview")
def overview(ctx: ContextDep, id: UUID, q: Annotated[analysis.Trend, Query()]) -> Overview:
    return analysis.summary(ctx, id, q)


@router.get("/diagnosis/pareto")
def pareto(ctx: ContextDep, id: UUID, q: Annotated[analysis.Selection, Query()]) -> Pareto:
    return analysis.ranked(ctx, id, q)


@router.get("/diagnosis/variance")
def variance(ctx: ContextDep, id: UUID, q: Annotated[analysis.Comparison, Query()]) -> Variance:
    return analysis.compare(ctx, id, q)


@router.get("/cost-control")
def control(
    ctx: ContextDep,
    id: UUID,
    as_of: date | None = None,
    tolerance: Annotated[float, Query(ge=0, le=1)] = 0.05,
) -> Control:
    return analysis.control(ctx, id, as_of, tolerance)


@router.get("/forecast")
def forecast(
    ctx: ContextDep, id: UUID, q: Annotated[predictions.ForecastQuery, Query()]
) -> Forecast:
    df, currency = repository.records(ctx.session, ctx.workspace.id, id)
    return predictions.project(df, currency, q)


@router.get("/anomalies")
def anomalies(
    ctx: ContextDep, id: UUID, q: Annotated[predictions.AnomalyQuery, Query()]
) -> Anomalies:
    df, currency = repository.transactions(ctx.session, ctx.workspace.id, id)
    return predictions.review(df, currency, q)
