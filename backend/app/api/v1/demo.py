from datetime import date
from typing import Annotated
from uuid import NAMESPACE_URL, UUID, uuid5

from fastapi import APIRouter, Depends, Query, Response

from app.analytics.optimization import Budget, Plan, Staffing
from app.analytics.risk import Risk, Simulation
from app.api.v1 import planning, reports, scenarios, workspaces
from app.api.v1.deps import SessionDep, WorkspaceContext, require_origin
from app.core.errors import DomainError
from app.models import User, Workspace
from app.repositories import analysis as repository
from app.repositories import datasets
from app.schemas.analysis import Control, Overview, Pareto, Variance
from app.schemas.data import Detail, Listing, Summary
from app.schemas.predictions import Anomalies, Forecast
from app.schemas.scenarios import Assumptions, SavedList, ScenarioResult
from app.services import analysis, predictions
from app.services.reports import Report

router = APIRouter(prefix="/demo")
WORKSPACES = tuple(
    uuid5(NAMESPACE_URL, "stratum/demo/" + source) for source in ("synthetic", "public")
)


@router.get("/datasets")
def listing(session: SessionDep) -> Listing:
    return Listing(
        items=[
            Summary.model_validate(row) for w in WORKSPACES for row in datasets.listing(session, w)
        ]
    )


def context(session: SessionDep, id: UUID) -> WorkspaceContext:
    for w in WORKSPACES:
        if any(row["id"] == id for row in datasets.listing(session, w)):
            user = session.get(User, w)
            workspace = session.get(Workspace, w)
            if user and workspace:
                return WorkspaceContext(session, user, workspace)
    raise DomainError(404, "not_found", "Demo dataset not found.")


Demo = Annotated[WorkspaceContext, Depends(context)]
read = APIRouter(prefix="/datasets/{id}")
calculate = [Depends(require_origin)]


@read.get("")
def detail(ctx: Demo, id: UUID) -> Detail:
    return Detail.model_validate(workspaces.detail(ctx, id))


@read.get("/scenarios")
def saved(ctx: Demo, id: UUID) -> SavedList:
    return scenarios.listing(ctx, id, 50, 0)


@read.post("/scenarios/simulate", dependencies=calculate)
def simulate(ctx: Demo, id: UUID, body: Assumptions) -> ScenarioResult:
    return scenarios.simulate(ctx, id, body)


@read.post("/risk/monte-carlo", dependencies=calculate)
def risk(ctx: Demo, id: UUID, body: Simulation) -> Risk:
    return planning.risk(ctx, id, body)


@read.post("/optimize/budget", dependencies=calculate)
def budget(ctx: Demo, id: UUID, body: Budget) -> Plan:
    return planning.budget(ctx, id, body)


@read.post("/optimize/workforce", dependencies=calculate)
def workforce(ctx: Demo, id: UUID, body: Staffing) -> Plan:
    return planning.workforce(ctx, id, body)


@read.get("/report")
def preview(ctx: Demo, id: UUID, sections: reports.Sections = reports.DEFAULT) -> Report:
    return reports.preview(ctx, id, sections)


@read.get("/report.pdf", response_class=Response)
def document(ctx: Demo, id: UUID, sections: reports.Sections = reports.DEFAULT) -> Response:
    return reports.document(ctx, id, sections)


@read.get("/report.xlsx", response_class=Response)
def workbook(ctx: Demo, id: UUID, sections: reports.Sections = reports.DEFAULT) -> Response:
    return reports.workbook(ctx, id, sections)


@read.get("/overview")
def overview(ctx: Demo, id: UUID, q: Annotated[analysis.Trend, Query()]) -> Overview:
    return analysis.summary(ctx, id, q)


@read.get("/diagnosis/pareto")
def pareto(ctx: Demo, id: UUID, q: Annotated[analysis.Selection, Query()]) -> Pareto:
    return analysis.ranked(ctx, id, q)


@read.get("/diagnosis/variance")
def variance(ctx: Demo, id: UUID, q: Annotated[analysis.Comparison, Query()]) -> Variance:
    return analysis.compare(ctx, id, q)


@read.get("/cost-control")
def control(
    ctx: Demo,
    id: UUID,
    as_of: date | None = None,
    tolerance: Annotated[float, Query(ge=0, le=1)] = 0.05,
) -> Control:
    return analysis.control(ctx, id, as_of, tolerance)


@read.get("/forecast")
def forecast(ctx: Demo, id: UUID, q: Annotated[predictions.ForecastQuery, Query()]) -> Forecast:
    df, currency = repository.records(ctx.session, ctx.workspace.id, id)
    return predictions.project(df, currency, q)


@read.get("/anomalies")
def anomalies(ctx: Demo, id: UUID, q: Annotated[predictions.AnomalyQuery, Query()]) -> Anomalies:
    df, currency = repository.transactions(ctx.session, ctx.workspace.id, id)
    return predictions.review(df, currency, q)


router.include_router(read)
