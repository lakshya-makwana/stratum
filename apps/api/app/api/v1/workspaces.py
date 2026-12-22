import json
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Query, Request, UploadFile
from pydantic import BaseModel

from app.adapters.site_operations import adapt
from app.api.v1.deps import ContextDep, require_origin
from app.ingestion import LIMIT, apply_mapping, check_quality, invalid, read_table, suggest_mapping
from app.repositories.datasets import change, find, listing, persist
from app.schemas.auth import WorkspaceResponse
from app.schemas.data import Detail, Listing, Preview, Quality
from app.synthetic import Config, generate

router = APIRouter()
write = [Depends(require_origin)]


@router.get("/workspace")
def workspace(ctx: ContextDep) -> WorkspaceResponse:
    return WorkspaceResponse(id=ctx.workspace.id, name=ctx.workspace.name, email=ctx.user.email)


@router.get("/datasets", response_model=Listing)
def datasets(ctx: ContextDep) -> dict[str, list[dict[str, Any]]]:
    return {"items": listing(ctx.session, ctx.workspace.id)}


@router.post("/datasets/preview", response_model=Preview | Quality, dependencies=write)
@router.post("/datasets", response_model=Detail, dependencies=write)
def upload(  # noqa: PLR0913
    ctx: ContextDep,
    file: UploadFile,
    mapping: Annotated[str, Form()] = "",
    dayfirst: Annotated[bool, Form()] = False,
    name: Annotated[str, Form()] = "",
    *,
    request: Request,
) -> dict[str, Any]:
    df = read_table(file.file.read(LIMIT + 1), file.filename or "")
    preview = request.url.path.endswith("/preview")
    if preview and not mapping:
        return dict(
            columns=df.columns.tolist(),
            sample=df.head(3).values.tolist(),
            mapping=suggest_mapping(df.columns.tolist()),
        )
    try:
        m = json.loads(mapping)
    except ValueError as e:
        raise invalid("Invalid mapping.") from e
    if not isinstance(m, dict) or not all(isinstance(v, str) for v in m.values()):
        raise invalid("Invalid mapping.")
    d = apply_mapping(df, m, dayfirst)
    if preview:
        return check_quality(d)[1]
    return persist(ctx.session, ctx.workspace.id, name, "upload", d, m)


@router.post("/datasets/synthetic", response_model=Detail, dependencies=write)
def synthetic(
    ctx: ContextDep, seed: Annotated[int, Query(ge=0, le=4294967295)] = 42
) -> dict[str, Any]:
    data, plans, snaps = adapt(generate(Config(seed)))
    return persist(
        ctx.session,
        ctx.workspace.id,
        f"Site operations · {seed}",
        "synthetic",
        data,
        {},
        plans,
        snaps,
    )


@router.get("/datasets/{id}", response_model=Detail)
def detail(ctx: ContextDep, id: UUID) -> dict[str, Any]:
    return find(ctx.session, ctx.workspace.id, id)


@router.get("/datasets/{id}/{section}")
def section_data(ctx: ContextDep, id: UUID, section: Literal["quality", "capabilities"]) -> Any:
    return detail(ctx, id)[section]


class Setting(BaseModel):
    category: str
    behaviour: Literal["fixed", "variable"]


@router.post("/datasets/{id}/categories", response_model=Detail, dependencies=write)
def settings(ctx: ContextDep, id: UUID, body: Setting) -> dict[str, Any]:
    return change(ctx.session, ctx.workspace.id, id, body.category, body.behaviour)
