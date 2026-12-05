# Phase 0 — Foundation (about 3 days)

## Goal
A working monorepo where both apps build, lint, type-check and test in CI, with the database connected and the design tokens in place. No product features.

## Tasks
1. Create the repository layout from `02-ARCHITECTURE.md`. `Makefile` targets: `dev`, `check`, `test`, `migrate`, `seed`.
2. API: FastAPI app factory, `core/config.py`, `core/db.py`, error envelope handler, health endpoint, structured logging. Alembic initialised.
3. Database: Postgres via `docker-compose.yml`. First migration creates `users`, `workspaces`.
4. Auth: register, login, logout with JWT in httpOnly cookie; `workspace_context` dependency.
5. Web: Next.js with Tailwind, shadcn/ui, `next/font`, tokens in `styles/tokens.css`, light and dark themes, app shell (sidebar, header) with no pages beyond login and an empty datasets list.
6. OpenAPI type generation wired into the web app; typed `api-client.ts`.
7. CI workflow: lint, types, tests for both apps against a Postgres service.
8. `.env.example`, a short root `README.md` (what it is, how to run), `.gitignore`.

## Acceptance criteria
- `make check` passes locally and in CI.
- A user can register, log in, see the empty datasets page in light and dark mode, and log out.
- Unauthenticated requests to protected endpoints return the error envelope with 401.
- Generated API types are committed and `make check` fails if they are stale.

## Out of scope
Any dataset, analytics or chart code.
