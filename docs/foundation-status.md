# Phase 0 foundation checkpoint

For the current implementation see [Phase 1](data-centre.md).

Understand the business. Simulate decisions. Optimise outcomes.

The new source of truth is [stratum-spec/README.md](stratum-spec/README.md), supplied in December 2026. Earlier retail specifications and implementation records remain as historical prototype documentation. The prototype's code and package configuration are preserved; its original README is saved in [prototype-readme.md](prototype-readme.md).

## Run the new stack

Requires Node.js 24+, npm, Python 3.12 through `uv`, and Docker Compose (or a local PostgreSQL instance).

```sh
cp .env.example .env
# Replace JWT_SECRET in .env with: openssl rand -hex 32
docker compose up -d db
make install
make migrate
make dev
```

Open http://localhost:3000/register. The API listens on http://127.0.0.1:8000, with its OpenAPI explorer at `/docs`. The web app proxies `/api/*` to the API, keeping authentication on the same origin. `API_INTERNAL_URL` can override the upstream for Next.js; set it in the web process environment when needed. API settings load from the root `.env`.

`COOKIE_SECURE=false` is for local HTTP only. Deployment requires HTTPS and `COOKIE_SECURE=true`; `WEB_ORIGIN` must match the browser origin exactly. Keep the API behind the same-origin proxy.

## Implemented

- Separate `apps/api` and `apps/web`, a PostgreSQL 16 Compose service, lockfiles, environment example and root Makefile.
- FastAPI app factory, typed settings, database session dependency, database health check, structured request logging, consistent error envelope, origin validation and per-client auth rate limiting.
- Initial Alembic migration for users and private workspaces. `session_version` supports refresh-token rotation and account-wide logout revocation.
- Registration, login, refresh and logout; Argon2id hashing; short access expiry; HTTP-only cookies; secure cookies by default, with explicit local HTTP override.
- Workspace derived from the authenticated owner, without a user-supplied workspace ID. Integration tests verify distinct account workspaces and rejection of invalid tokens.
- Next.js account forms and empty Data Centre, responsive sidebar, server-initialised light/dark/system theme, persisted theme cookie, loading and retry states.
- Tailwind and shadcn-style UI primitives, with locally hosted Geist through `next/font`. No runtime font service is required.
- OpenAPI export and generated client types with freshness checks. TanStack Query handles server state; react-hook-form and zod validate inputs.
- API integration tests against PostgreSQL, web unit tests, Chromium smoke tests and a CI workflow using PostgreSQL 16.

## Verify

```sh
make check                 # lint, formatting, strict types, contract freshness, tests
make build                 # production web build
cd apps/web
npx playwright install chromium
npm run test:smoke         # both services must be running
```

Integration tests use real PostgreSQL and roll back each test. Use a dedicated local or CI database. Browser smoke tests create synthetic test accounts. `make api-types` refreshes the committed OpenAPI schema and generated TypeScript; stale contracts fail `make check`.

CI runs both apps' checks against PostgreSQL 16, builds the web app and runs browser smoke tests. The existing prototype retains its separate verification workflow.

## Scope and limits

Phase 1 has not started. There are no canonical datasets or analytics in the new stack. The empty dataset response is the Phase 0 contract and will become a workspace-filtered repository query in Phase 1. No cloud service has been provisioned or deployed. `make seed` explains that dataset seeding belongs to Phase 1.

Auth refresh rotation invalidates all previous tokens for the account; multiple independent device sessions are not modelled. The rate limiter is in memory per API process. These are explicit foundation choices.

Local database verification uses a separate PostgreSQL 17 cluster because Docker is unavailable in this environment; Compose and CI target PostgreSQL 16 as specified. Remote CI results are not claimed until the workflow runs on GitHub.

## Verification results

Verified locally on 6 December 2026:

- `make migrate`: initial migration applied to the isolated PostgreSQL database.
- `make check`: passed lint, formatting, strict Python/TypeScript checks and generated API contract freshness checks; 11 API tests and 4 web tests passed without warnings. API statement coverage was 97.70%.
- `make build`: production Next.js build passed.
- Chromium smoke: 2 tests passed, covering register, login, logout, cookie persistence, unauthenticated redirect, theme persistence, validation and tablet overflow. No browser page errors were observed.
- Light and dark screenshots reviewed for registration, login and the empty Data Centre; tablet validation screenshot reviewed.
- Web dependency installation audit: zero known vulnerabilities reported after updating Vitest.
- Existing root prototype: its original 20 tests and production build passed before work began; source and dependencies were preserved.

Screenshots are produced under the ignored `apps/web/test-results` directory. GitHub CI has been configured but has not been run remotely. Phase 1 remains unstarted pending the specification's phase boundary.
