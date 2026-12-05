from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.errors import DomainError
from app.models import User, Workspace
from app.services import auth

SessionDep = Annotated[Session, Depends(get_session)]


def current_user(request: Request, session: SessionDep) -> User:
    return auth.authenticate(session, request.cookies.get("stratum_access", ""))


UserDep = Annotated[User, Depends(current_user)]


@dataclass(frozen=True)
class WorkspaceContext:
    session: Session
    user: User
    workspace: Workspace


def workspace_context(session: SessionDep, user: UserDep) -> WorkspaceContext:
    return WorkspaceContext(session=session, user=user, workspace=auth.workspace(session, user))


ContextDep = Annotated[WorkspaceContext, Depends(workspace_context)]


def require_origin(request: Request) -> None:
    if request.headers.get("origin") != request.app.state.settings.web_origin:
        raise DomainError(403, "invalid_origin", "This request must come from the Stratum web app.")

