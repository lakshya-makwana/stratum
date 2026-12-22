from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.errors import DomainError
from app.core.rate_limit import AuthLimiter
from app.core.security import read_token
from app.main import create_app


def test_expired_token_is_rejected() -> None:
    expired = jwt.encode(
        {
            "sub": str(uuid4()),
            "ver": 0,
            "kind": "access",
            "iat": datetime.now(UTC),
            "exp": datetime.now(UTC) - timedelta(seconds=1),
            "iss": "stratum",
            "aud": "stratum-web",
        },
        get_settings().jwt_secret.get_secret_value(),
        algorithm="HS256",
    )
    with pytest.raises(DomainError) as caught:
        read_token(expired, "access")
    assert caught.value.status == 401


def test_rate_limit_is_per_client() -> None:
    limiter = AuthLimiter(1)
    assert limiter.allows("first")
    assert not limiter.allows("first")
    assert limiter.allows("second")


def test_auth_route_returns_rate_limit_envelope() -> None:
    app = create_app()
    with TestClient(app) as client:
        for _ in range(get_settings().auth_attempts_per_minute):
            client.post("/api/v1/auth/login")
        result = client.post("/api/v1/auth/login")
    assert result.status_code == 429
    assert result.json()["error"]["code"] == "rate_limited"
