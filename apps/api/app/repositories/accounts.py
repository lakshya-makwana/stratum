from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, Workspace


def user_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == email))


def user_by_id(session: Session, user_id: UUID) -> User | None:
    return session.get(User, user_id)


def create_account(session: Session, email: str, hashed_password: str) -> tuple[User, Workspace]:
    user = User(email=email, password_hash=hashed_password)
    session.add(user)
    session.flush()
    workspace = Workspace(owner_id=user.id, name="My workspace")
    session.add(workspace)
    session.commit()
    return user, workspace


def workspace_for_owner(session: Session, owner_id: UUID) -> Workspace | None:
    return session.scalar(select(Workspace).where(Workspace.owner_id == owner_id))


def revoke_sessions(session: Session, user: User) -> None:
    user.session_version += 1
    session.commit()

