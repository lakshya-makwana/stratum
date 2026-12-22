from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../../.env", extra="ignore")

    database_url: str = "postgresql+psycopg://stratum:stratum@127.0.0.1:5433/stratum"
    jwt_secret: SecretStr = Field(min_length=32)
    web_origin: str = "http://localhost:3000"
    cookie_secure: bool = True
    access_minutes: int = 15
    refresh_days: int = 7
    auth_attempts_per_minute: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
