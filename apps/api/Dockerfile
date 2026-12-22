FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /usr/local/bin/uv
WORKDIR /srv/api
ENV APP_ENV=production PATH="/srv/api/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache && useradd --create-home stratum
COPY app ./app
COPY scripts ./scripts
COPY migrations ./migrations
COPY alembic.ini ./
RUN mkdir .data && chown stratum .data
USER stratum
EXPOSE 8000
CMD ["sh", "-ec", "alembic upgrade head && exec uvicorn app.main:create_app --factory --no-access-log --no-server-header --limit-concurrency 24 --host 0.0.0.0 --port ${PORT:-8000}"]
