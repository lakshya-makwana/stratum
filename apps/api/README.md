# Backend · FastAPI

This service owns authentication, workspace access, dataset imports, analytics and report generation. Only the API connects to PostgreSQL. The browser sends same-origin requests through the [frontend](../web).

## Code map

| Directory | Responsibility |
| --- | --- |
| [app/api/v1](app/api/v1) | HTTP endpoints, origin checks and authentication dependencies |
| [app/core](app/core) | Configuration, database connections, security and logging |
| [app/schemas](app/schemas) | Request and response contracts |
| [app/services](app/services) | Business rules and workspace operations |
| [app/repositories](app/repositories) | Workspace-scoped SQL |
| [app/analytics](app/analytics) | Forecasts, anomaly detection, scenarios, optimization and risk |
| [app/reports](app/reports) | PDF and workbook renderers |
| [migrations](migrations) | Alembic schema history |
| [tests](tests) | Automated tests |

## Development

Follow the [root setup](../../README.md#run-locally). Run commands from the repository root. Use local or disposable PostgreSQL for tests. Set TEST_DATABASE_URL explicitly when using a nondefault test database.

- `make dev` starts both services. [Interactive API documentation](http://127.0.0.1:8000/docs) is available in development.
- `make api-types` updates the web client's generated types after contract changes.
- `make check` verifies formatting, types, contracts, tests and coverage.

## Publication checklist

1. Build [the Dockerfile](Dockerfile) with this directory as the build context. The [Render blueprint](../../render.yaml) supplies the production defaults. Use a dedicated database and verify backups before a schema change.
2. Set APP_ENV to production, COOKIE_SECURE to true and WEB_ORIGIN to the exact HTTPS frontend origin without a trailing slash. Supply a unique JWT_SECRET generated with `openssl rand -hex 32`. Rotating it invalidates sessions.
3. Supply the pooled DATABASE_URL and direct DATABASE_URL_UNPOOLED from the same Neon branch and database. Preserve sslmode=require or stronger and the original channel binding setting. Keep these secrets in the API host's environment.
4. Release one instance at a time. The container runs Alembic before serving traffic and stops if migration fails. Demo seeding is a separate operation. Run `python -m scripts.seed` only when initializing a new demo database. The current Neon demo already has both datasets.
5. Verify `/live` for process liveness and `/api/v1/health` for database readiness. Both should return HTTP 200. Production disables the interactive docs and OpenAPI schema. An anonymous request to `/api/v1/workspace` should return 401.
6. Configure the frontend proxy and verify health through the web origin. Check login, logout, demo navigation and exports. Use a disposable environment for the full Playwright suite because it writes accounts and data.

## Operations

Logs include the route template, status, duration and X-Request-ID. Match the response ID to the server logs. Database timeouts return 503. Review origin and cookie settings for 403 responses. A 429 response includes Retry-After.

Request limits apply per process and client address. A proxy can make several visitors share an address. Configure trusted proxy handling and shared rate limits at the edge before scaling out. Monitor memory during concurrent analytics or large imports. The API accepts a 20 MB file plus multipart overhead, but the frontend host can impose a lower limit.

For a failed release, restore the previous compatible image. Review schema compatibility before rolling back and restore a verified backup if necessary. Do not run a destructive downgrade automatically.
