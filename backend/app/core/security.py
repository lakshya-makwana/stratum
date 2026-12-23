from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.errors import DomainError

password_hash = PasswordHash.recommended()


def make_token(user_id: UUID, version: int, kind: str) -> str:
    settings = get_settings()
    lifetime = (
        timedelta(minutes=settings.access_minutes)
        if kind == "access"
        else timedelta(days=settings.refresh_days)
    )
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": str(user_id),
            "ver": version,
            "kind": kind,
            "iat": now,
            "exp": now + lifetime,
            "iss": "stratum",
            "aud": "stratum-web",
        },
        settings.jwt_secret.get_secret_value(),
        algorithm="HS256",
    )


def read_token(token: str, kind: str) -> tuple[UUID, int]:
    try:
        claims = jwt.decode(
            token,
            get_settings().jwt_secret.get_secret_value(),
            algorithms=["HS256"],
            issuer="stratum",
            audience="stratum-web",
            options={"require": ["sub", "ver", "kind", "iat", "exp"]},
        )
        if claims["kind"] != kind or not isinstance(claims["ver"], int):
            raise ValueError("Invalid token claims")
        return UUID(claims["sub"]), claims["ver"]
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise DomainError(401, "unauthenticated", "Sign in to access this workspace.") from exc
