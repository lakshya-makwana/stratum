from fastapi import APIRouter

from app.api.v1.deps import ContextDep
from app.schemas.auth import DatasetList, WorkspaceResponse

router = APIRouter()


@router.get("/workspace", response_model=WorkspaceResponse)
def workspace(ctx: ContextDep) -> WorkspaceResponse:
    return WorkspaceResponse(id=ctx.workspace.id, name=ctx.workspace.name, email=ctx.user.email)


@router.get("/datasets", response_model=DatasetList)
def datasets(ctx: ContextDep) -> DatasetList:
    return DatasetList(items=[])

