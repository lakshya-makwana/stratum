from alembic import context

from app.core.db import get_engine
from app.models import Base

if context.is_offline_mode():
    raise RuntimeError("Run migrations with a PostgreSQL connection.")

with get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()

