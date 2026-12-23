from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import make_token
from app.models import User

ACCOUNT = {"email": "analyst@example.com", "password": "a-long-private-password"}


def test_register_login_and_logout_revoke_old_tokens(client: TestClient) -> None:
    registration = client.post("/api/v1/auth/register", json=ACCOUNT)
    assert registration.status_code == 201
    workspace_id = registration.json()["id"]
    cookie = client.cookies.get("stratum_access")
    refresh = client.cookies.get("stratum_refresh")
    assert client.get("/api/v1/datasets").json() == {"items": []}
    assert client.post("/api/v1/auth/logout").status_code == 204
    client.cookies.set("stratum_access", cookie or "")
    client.cookies.set("stratum_refresh", refresh or "")
    assert client.get("/api/v1/workspace").status_code == 401
    assert client.post("/api/v1/auth/refresh").status_code == 401
    login = client.post("/api/v1/auth/login", json=ACCOUNT)
    assert login.status_code == 200
    assert login.json()["id"] == workspace_id


def test_passwords_are_hashed_and_cookies_are_http_only(
    client: TestClient, session: Session
) -> None:
    response = client.post("/api/v1/auth/register", json=ACCOUNT)
    user = session.scalar(select(User).where(User.email == ACCOUNT["email"]))
    assert user is not None
    assert user.password_hash.startswith("$argon2id$")
    assert user.password_hash != ACCOUNT["password"]
    for cookie in response.headers.get_list("set-cookie"):
        assert "HttpOnly" in cookie
        assert "SameSite=lax" in cookie
        assert "Path=/api/v1" in cookie


def test_two_accounts_have_separate_workspaces(client: TestClient) -> None:
    first = client.post("/api/v1/auth/register", json=ACCOUNT).json()
    client.post("/api/v1/auth/logout")
    second = client.post(
        "/api/v1/auth/register", json={**ACCOUNT, "email": "other@example.com"}
    ).json()
    assert first["id"] != second["id"]
    assert client.get("/api/v1/workspace").json() == second
    assert client.get(f"/api/v1/workspaces/{first['id']}").status_code == 404


def test_refresh_rotates_and_revokes_previous_session(client: TestClient) -> None:
    client.post("/api/v1/auth/register", json=ACCOUNT)
    previous_access = client.cookies.get("stratum_access")
    previous_refresh = client.cookies.get("stratum_refresh")
    assert client.post("/api/v1/auth/refresh").status_code == 200
    assert client.get("/api/v1/workspace").status_code == 200
    client.cookies.clear()
    client.cookies.set("stratum_access", previous_access or "")
    client.cookies.set("stratum_refresh", previous_refresh or "")
    assert client.get("/api/v1/workspace").status_code == 401
    assert client.post("/api/v1/auth/refresh").status_code == 401


def test_invalid_credentials_duplicate_email_and_validation(client: TestClient) -> None:
    assert client.post("/api/v1/auth/login", json=ACCOUNT).status_code == 401
    client.post("/api/v1/auth/register", json=ACCOUNT)
    duplicate = client.post(
        "/api/v1/auth/register", json={**ACCOUNT, "email": "ANALYST@example.com"}
    )
    assert duplicate.status_code == 409
    wrong = client.post("/api/v1/auth/login", json={**ACCOUNT, "password": "incorrect-password"})
    assert wrong.status_code == 401
    invalid = client.post("/api/v1/auth/register", json={"email": "bad", "password": "short"})
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "validation_failed"


def test_auth_requires_same_origin(client: TestClient) -> None:
    for origin in ("https://foreign.example", "null", ""):
        response = client.post("/api/v1/auth/register", json=ACCOUNT, headers={"Origin": origin})
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "invalid_origin"


def test_protected_endpoints_reject_missing_forged_or_wrong_kind_tokens(client: TestClient) -> None:
    for token in (
        "",
        "forged",
        make_token(uuid4(), 0, "access"),
        make_token(uuid4(), 0, "refresh"),
    ):
        client.cookies.clear()
        client.cookies.set("stratum_access", token)
        for path in ("/api/v1/workspace", "/api/v1/datasets"):
            result = client.get(path)
            assert result.status_code == 401
            assert result.json()["error"]["code"] == "unauthenticated"


def test_health_checks_database(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.json() == {"status": "ok"}
