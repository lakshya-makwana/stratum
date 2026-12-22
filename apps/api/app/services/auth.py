from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import DomainError
from app.core.security import password_hash, read_token
from app.models import User, Workspace
from app.repositories import accounts
from app.schemas.auth import Credentials, WorkspaceResponse

_dummy_hash = password_hash.hash("unused-timing-equalisation-password")


def register(session: Session, credentials: Credentials) -> User:
    try:
        user, _ = accounts.create_account(
            session, str(credentials.email).lower(), password_hash.hash(credentials.password)
        )
    except IntegrityError as exc:
        session.rollback()
        raise DomainError(
            409, "account_exists", "An account with this email already exists."
        ) from exc
    return user


def login(session: Session, credentials: Credentials) -> User:
    user = accounts.user_by_email(session, str(credentials.email).lower())
    verified = password_hash.verify(
        credentials.password,
        user.password_hash if user and user.password_hash != "!" else _dummy_hash,
    )
    if user is None or user.password_hash == "!" or not verified:
        raise DomainError(401, "invalid_credentials", "Email or password is incorrect.")
    return user


def authenticate(session: Session, token: str, kind: str = "access") -> User:
    user_id, version = read_token(token, kind)
    user = accounts.user_by_id(session, user_id)
    if user is None or user.session_version != version:
        raise DomainError(401, "unauthenticated", "Sign in to access this workspace.")
    return user


def workspace(session: Session, user: User) -> Workspace:
    result = accounts.workspace_for_owner(session, user.id)
    if result is None:
        raise DomainError(404, "not_found", "Workspace not found.")
    return result


def describe_workspace(session: Session, user: User) -> WorkspaceResponse:
    current = workspace(session, user)
    return WorkspaceResponse(id=current.id, name=current.name, email=user.email)


def logout(session: Session, user: User) -> None:
    accounts.revoke_sessions(session, user)
