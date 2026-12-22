from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    return create_engine(
        get_settings().database_url,
        pool_pre_ping=True,
        pool_size=4,
        max_overflow=2,
        pool_timeout=8,
        connect_args={"connect_timeout": 8},
        hide_parameters=True,
    )


def get_session() -> Iterator[Session]:
    with sessionmaker(get_engine())() as session:
        yield session
