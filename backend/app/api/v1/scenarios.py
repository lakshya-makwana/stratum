from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.v1.deps import ContextDep, require_origin
from app.repositories import scenarios as repository
from app.schemas.scenarios import (
    Assumptions,
    SavedList,
    SavedScenario,
    SaveScenario,
    ScenarioResult,
)
from app.services import scenarios

router = APIRouter(prefix="/datasets/{id}/scenarios")
write = [Depends(require_origin)]


@router.post("/simulate", dependencies=write)
def simulate(ctx: ContextDep, id: UUID, body: Assumptions) -> ScenarioResult:
    return scenarios.simulate(ctx, id, body)


@router.post("", dependencies=write, status_code=201)
def save(ctx: ContextDep, id: UUID, body: SaveScenario) -> SavedScenario:
    return scenarios.save(ctx, id, body)


@router.get("")
def listing(
    ctx: ContextDep,
    id: UUID,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> SavedList:
    return repository.listing(ctx.session, ctx.workspace.id, id, limit, offset)


@router.delete("/{scenario_id}", dependencies=write, status_code=204)
def delete(ctx: ContextDep, id: UUID, scenario_id: UUID) -> None:
    repository.delete(ctx.session, ctx.workspace.id, id, scenario_id)
