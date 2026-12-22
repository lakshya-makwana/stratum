import secrets

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.body_limit import JSON_LIMIT
from app.core.config import Settings
from app.main import create_app


def production(**overrides: object) -> Settings:
    return Settings.model_validate(
        {
            "app_env": "production",
            "cookie_secure": True,
            "web_origin": "https://web.example.com",
            "jwt_secret": secrets.token_hex(32),
            "database_url": "postgresql://db-pooler.example.com/app?sslmode=require",
            "database_url_unpooled": "postgresql://db.example.com/app?sslmode=require",
            **overrides,
        }
    )


@pytest.mark.parametrize(
    "fields",
    [
        {"cookie_secure": False},
        {"web_origin": "http://localhost:3000"},
        {"web_origin": "https://example.com/path"},
        {"jwt_secret": "replace-with-a-random-secret-at-least-32-characters-long"},
        {"database_url": "postgresql://db/app"},
        {"database_url_unpooled": None},
        {"database_url_unpooled": "postgresql://db-pooler.example.com/app?sslmode=require"},
    ],
)
def test_unsafe_release_rejected(fields: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        production(**fields)


def test_release_boundaries(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("app.main.get_settings", lambda: production(auth_attempts_per_minute=1))
    with TestClient(create_app()) as client:
        assert client.get("/live").json() == {"status": "ok"}
        assert client.get("/openapi.json").status_code == 404
        assert client.get("/docs").status_code == 404
        first = client.post("/api/v1/auth/login", json={})
        response = client.post("/api/v1/auth/login", json={})
        assert response.status_code == 429
        assert response.headers["retry-after"] == "60"
        assert response.headers["cache-control"] == "no-store"
        assert first.headers["x-request-id"] != response.headers["x-request-id"]


def test_request_size() -> None:
    with TestClient(create_app()) as client:
        payload = b"x" * (JSON_LIMIT + 1)
        for body in (payload, iter([payload])):
            response = client.post(
                "/api/v1/auth/login", content=body, headers={"Content-Type": "application/json"}
            )
            assert response.status_code == 413
            assert response.json()["error"]["code"] == "request_too_large"
