import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

os.environ.setdefault("JWT_SECRET", "test-secret-for-stratum-only-at-least-32-characters")
os.environ.setdefault("COOKIE_SECURE", "false")
os.environ.setdefault("AUTH_ATTEMPTS_PER_MINUTE", "100")

from app.core.config import get_settings  # noqa: E402
from app.core.db import get_session  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine(get_settings().database_url)
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection, join_transaction_mode="create_savepoint") as current:
            yield current
        transaction.rollback()
    engine.dispose()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(
        app, base_url="http://localhost", headers={"Origin": "http://localhost:3000"}
    ) as current:
        yield current
