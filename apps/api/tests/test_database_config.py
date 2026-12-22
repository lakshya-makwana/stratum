from app.core.config import Settings


def test_neon_driver_preserves_tls_options() -> None:
    settings = Settings.model_validate(
        dict(
            database_url="postgresql://db-pooler.example.com/db?sslmode=require&channel_binding=require",
            database_url_unpooled="postgres://db.example.com/db?sslmode=require",
            jwt_secret="x" * 32,
        )
    )
    assert settings.database_url == (
        "postgresql+psycopg://db-pooler.example.com/db?sslmode=require&channel_binding=require"
    )
    assert (
        settings.database_url_unpooled == "postgresql+psycopg://db.example.com/db?sslmode=require"
    )
