from functools import lru_cache
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../../.env", "../../.env.local"),
        hide_input_in_errors=True,
        env_ignore_empty=True,
        extra="ignore",
    )

    app_env: Literal["development", "production"] = "development"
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
    access_minutes: int = Field(default=15, gt=0)
    refresh_days: int = Field(default=7, gt=0)
    auth_attempts_per_minute: int = Field(default=10, gt=0)

    @model_validator(mode="after")
    def validate_deployment(self) -> Self:
        if self.app_env != "production":
            return self
        origin = urlsplit(self.web_origin)
        if (
            origin.scheme != "https"
            or not origin.hostname
            or origin.username is not None
            or self.web_origin != f"https://{origin.netloc}"
            or not self.cookie_secure
        ):
            raise ValueError(
                "Set WEB_ORIGIN to an HTTPS origin without a path and enable secure cookies."
            )
        if self.jwt_secret.get_secret_value().startswith(
            ("replace-with-", "ci-only-", "test-secret-")
        ):
            raise ValueError("Generate a dedicated production JWT_SECRET.")
        for url in (self.database_url, self.database_url_unpooled):
            if not url:
                raise ValueError("Set DATABASE_URL and DATABASE_URL_UNPOOLED.")
            db = make_url(url)
            if db.drivername != "postgresql+psycopg" or db.query.get("sslmode") not in {
                "require",
                "verify-ca",
                "verify-full",
            }:
                raise ValueError("Use PostgreSQL with TLS for both database connections.")
        if "-pooler." in (make_url(self.database_url_unpooled or "").host or ""):
            raise ValueError("Use a direct Neon URL for migrations.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
