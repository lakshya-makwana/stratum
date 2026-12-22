from alembic import context
from sqlalchemy import create_engine, pool

from app.core.config import get_settings
from app.models import Base

if context.is_offline_mode():
    raise RuntimeError("Run migrations with a PostgreSQL connection.")

settings = get_settings()
url = settings.database_url_unpooled or settings.database_url
with create_engine(url, poolclass=pool.NullPool).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()
