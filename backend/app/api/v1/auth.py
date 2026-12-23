from fastapi import APIRouter, Depends, Request, Response

from app.api.v1.deps import SessionDep, UserDep, require_origin
from app.core.config import get_settings
from app.core.security import make_token
from app.models import User
from app.schemas.auth import Credentials, WorkspaceResponse
from app.services import auth

router = APIRouter(prefix="/auth", dependencies=[Depends(require_origin)])


def set_cookies(response: Response, user: User) -> None:
    settings = get_settings()
    for kind, lifetime in (
        ("access", settings.access_minutes * 60),
        ("refresh", settings.refresh_days * 86400),
    ):
        response.set_cookie(
            f"stratum_{kind}",
            make_token(user.id, user.session_version, kind),
            httponly=True,
            secure=settings.cookie_secure,
            samesite="lax",
            max_age=lifetime,
            path="/api/v1",
        )


@router.post("/register", response_model=WorkspaceResponse, status_code=201)
def register(
    credentials: Credentials, session: SessionDep, response: Response
) -> WorkspaceResponse:
    user = auth.register(session, credentials)
    set_cookies(response, user)
    return auth.describe_workspace(session, user)


@router.post("/login", response_model=WorkspaceResponse)
def login(credentials: Credentials, session: SessionDep, response: Response) -> WorkspaceResponse:
    user = auth.login(session, credentials)
    set_cookies(response, user)
    return auth.describe_workspace(session, user)


@router.post("/refresh", response_model=WorkspaceResponse)
def refresh(request: Request, session: SessionDep, response: Response) -> WorkspaceResponse:
    user = auth.authenticate(session, request.cookies.get("stratum_refresh", ""), "refresh")
    auth.logout(session, user)
    set_cookies(response, user)
    return auth.describe_workspace(session, user)


@router.post("/logout", status_code=204)
def logout(session: SessionDep, user: UserDep, response: Response) -> None:
    auth.logout(session, user)
    for kind in ("access", "refresh"):
        response.delete_cookie(f"stratum_{kind}", path="/api/v1")
