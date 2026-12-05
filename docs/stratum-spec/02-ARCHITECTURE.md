# Architecture

Modular monolith: one API service, one web app, one PostgreSQL database. No microservices, no message broker in v1. Long-running work (forecast validation, Monte Carlo) runs inside the request with a bounded cost, or via FastAPI `BackgroundTasks` and a polled status endpoint if it exceeds about 5 seconds.

## Stack
| Layer | Choice |
| --- | --- |
| Web | Next.js (App Router), TypeScript strict, Tailwind CSS, shadcn/ui, Recharts, TanStack Query, TanStack Table, react-hook-form + zod |
| API | Python 3.12, FastAPI, Pydantic v2, pydantic-settings |
| Database | PostgreSQL 16, SQLAlchemy 2.0 (typed, async not required), Alembic |
| Analytics | pandas, numpy, scipy (including `linprog` and `milp`), scikit-learn, statsmodels, xgboost only if it earns its place in Phase 3 |
| Reports | reportlab (PDF), openpyxl (Excel) |
| Quality | ruff, mypy strict, pytest, eslint, prettier, Playwright (smoke only) |
| Delivery | Docker, docker-compose for local, GitHub Actions CI, Vercel (web), Render or Fly (API), Neon (Postgres) |

## Repository layout
```
stratum/
  apps/
    api/
      app/
        main.py
        core/            config.py, db.py, security.py, errors.py, logging.py
        api/v1/          one router module per resource; deps.py
        models/          SQLAlchemy tables
        schemas/         Pydantic request/response models
        repositories/    all SQL lives here
        services/        orchestration: load data, call analytics, persist
        analytics/       pure functions on DataFrames; no DB, no HTTP
        ingestion/       parsing, mapping, quality checks
        adapters/        site_operations.py (source tables to canonical frames)
        synthetic/       generator, config, ground truth
        reports/         pdf.py, excel.py
      migrations/
      tests/
      pyproject.toml
    web/
      src/
        app/             routes only; thin pages
        features/<name>/ components, hooks, api.ts per feature
        components/ui/   shadcn primitives
        components/charts/
        lib/             api-client.ts, format.ts, utils.ts
        styles/          tokens.css, globals.css
  docs/                  this specification
  docker-compose.yml
  Makefile               check, dev, test, migrate, seed
  .github/workflows/ci.yml
```

## Layering rules (API)
`router -> service -> repository` and `service -> analytics`.
- Routers validate input, call one service function, return a schema. No logic.
- Services load data through repositories, hand DataFrames to analytics, persist results if needed.
- `analytics/` imports nothing from the web framework or the database. It is deterministic given inputs and a seed, which makes it unit-testable against hand-computed values.
- Repositories are the only place that touches SQLAlchemy sessions.

## Database
All tables carry `workspace_id` (directly or via `dataset_id`) and every query filters by it.

| Table | Columns |
| --- | --- |
| `users` | id, email (unique), password_hash, created_at |
| `workspaces` | id, owner_id, name, created_at |
| `datasets` | id, workspace_id, name, source (`upload`/`synthetic`/`public`), mapping (jsonb), quality (jsonb), row_count, date_min, date_max, created_at |
| `records` | id, dataset_id, occurred_on (date), entity (text), category (text), kind (`cost`/`revenue`), amount (numeric 14,2), quantity (numeric, null), unit (text, null), meta (jsonb) |
| `category_settings` | dataset_id, category, behaviour (`variable`/`fixed`) |
| `entity_plans` | dataset_id, entity, contract_value, budgeted_cost, start_date, planned_end |
| `completion_snapshots` | dataset_id, entity, as_of, percent_complete |
| `scenarios` | id, dataset_id, name, assumptions (jsonb), result (jsonb), created_at |

Indexes: `records(dataset_id, occurred_on)`, `records(dataset_id, entity)`, `records(dataset_id, category)`. Bulk insert with `COPY` or SQLAlchemy `insert().values(list)` in chunks.

## API surface (`/api/v1`)
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/auth/register`, `/auth/login`, `/auth/logout` | JWT in httpOnly cookie |
| POST | `/datasets/preview` | multipart upload; returns columns, sample rows, suggested mapping |
| POST | `/datasets` | create from file + confirmed mapping |
| POST | `/datasets/synthetic` | generate and load the synthetic site-operations dataset (seed, size) |
| GET | `/datasets`, `/datasets/{id}` | list, detail |
| GET | `/datasets/{id}/quality` | data quality report |
| GET | `/datasets/{id}/capabilities` | which engines are available and why not |
| GET | `/datasets/{id}/overview` | KPIs and time series |
| GET | `/datasets/{id}/diagnosis/pareto`, `/diagnosis/variance` | query params for dimension and periods |
| GET | `/datasets/{id}/cost-control` | earned-value metrics and overrun flags per entity |
| GET | `/datasets/{id}/forecast` | target, horizon; returns model comparison, chosen forecast, intervals |
| GET | `/datasets/{id}/anomalies` | flagged records with reasons |
| POST | `/datasets/{id}/scenarios/simulate` | assumptions in, result out, not saved |
| GET/POST/DELETE | `/datasets/{id}/scenarios` | saved scenarios |
| POST | `/datasets/{id}/optimize/budget`, `/optimize/workforce` | assumptions in, plan and baseline comparison out |
| POST | `/datasets/{id}/risk/monte-carlo` | horizon, budget, simulations, seed |
| GET | `/datasets/{id}/report.pdf`, `/report.xlsx` | generated on request |
| GET | `/demo/*` | read-only mirror of the above for the demo dataset, no auth |

Errors use one envelope: `{"error": {"code": "...", "message": "...", "detail": {...}}}` with correct HTTP status. Engines that lack required data return 422 with `code: "capability_unavailable"` and the missing requirement.

## Configuration and environments
All configuration via environment variables loaded by `pydantic-settings`. `.env.example` is committed, `.env` is not. Local stack with `docker compose up`. CI runs lint, types, tests against a Postgres service container.
