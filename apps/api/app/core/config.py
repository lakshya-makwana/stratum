from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../../.env", "../../.env.local"), env_ignore_empty=True, extra="ignore"
    )

    database_url: str = "postgresql+psycopg://stratum:stratum@127.0.0.1:5433/stratum"
    database_url_unpooled: str | None = None

    @field_validator("database_url", "database_url_unpooled")
    @classmethod
    def psycopg_url(cls, value: str | None) -> str | None:
        if value and value.startswith(("postgresql://", "postgres://")):
            return "postgresql+psycopg://" + value.split("://", 1)[1]
        return value

    jwt_secret: SecretStr = Field(min_length=32)
    web_origin: str = "http://localhost:3000"
    cookie_secure: bool = True
    access_minutes: int = 15
    refresh_days: int = 7
    auth_attempts_per_minute: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
