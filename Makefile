.PHONY: dev check test migrate seed api-types install build
API = apps/api/.venv/bin

install:
	cd apps/api && uv sync --frozen --python 3.12
	npm ci --prefix apps/web

dev:
	python3 scripts/dev.py

check:
	cd apps/api && .venv/bin/ruff check app migrations scripts tests
	cd apps/api && .venv/bin/ruff format --check app migrations scripts tests
	cd apps/api && .venv/bin/mypy app scripts tests
	cd apps/api && PYTHONPATH=. .venv/bin/python scripts/export_openapi.py --check
	npm --prefix apps/web run api-types:check
	npm --prefix apps/web run lint
	npm --prefix apps/web run format:check
	npm --prefix apps/web run typecheck
	$(MAKE) test

test:
	cd apps/api && .venv/bin/pytest --cov=app --cov-report=term-missing --cov-fail-under=80
	npm --prefix apps/web test

migrate:
	cd apps/api && .venv/bin/alembic upgrade head

seed:
	cd apps/api && .venv/bin/python -m scripts.seed

api-types:
	cd apps/api && PYTHONPATH=. .venv/bin/python scripts/export_openapi.py
	npm --prefix apps/web run api-types

build:
	npm --prefix apps/web run build
