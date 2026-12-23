.PHONY: dev check test migrate seed api-types install build
API = backend/.venv/bin

install:
	cd backend && uv sync --frozen --python 3.12
	npm ci --prefix frontend

dev:
	python3 scripts/dev.py

check:
	cd backend && .venv/bin/ruff check app migrations scripts tests
	cd backend && .venv/bin/ruff format --check app migrations scripts tests
	cd backend && .venv/bin/mypy app scripts tests
	cd backend && PYTHONPATH=. .venv/bin/python scripts/export_openapi.py --check
	npm --prefix frontend run api-types:check
	npm --prefix frontend run lint
	npm --prefix frontend run format:check
	npm --prefix frontend run typecheck
	$(MAKE) test

test:
	cd backend && .venv/bin/pytest --cov=app --cov-report=term-missing --cov-fail-under=80
	npm --prefix frontend test

migrate:
	cd backend && .venv/bin/alembic upgrade head

seed:
	cd backend && .venv/bin/python -m scripts.seed

api-types:
	cd backend && PYTHONPATH=. .venv/bin/python scripts/export_openapi.py
	npm --prefix frontend run api-types

build:
	npm --prefix frontend run build
