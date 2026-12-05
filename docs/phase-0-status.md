# Phase 0 checkpoint

The new build specification is preserved in `docs/stratum-spec/`. The Next.js and
FastAPI stack is being built alongside the existing React/Vite prototype.

This is an incomplete implementation checkpoint, not a completed Phase 0 release.

## Written

- FastAPI application, configuration, error envelopes and structured logging.
- User/workspace models and initial Alembic migration.
- Registration, login, refresh and logout routes with cookie authentication.
- Workspace context dependency and initial protected endpoints.
- Next.js authentication forms, shell, theme toggle and empty datasets view.
- PostgreSQL Compose configuration and example environment settings.

## Still required before Phase 0 acceptance

- Complete dependency installation and verify both applications.
- Add frontend style tokens and global styles, export the OpenAPI contract and generate client types.
- Implement the root Makefile targets and full-stack CI checks.
- Run migrations and integration tests against PostgreSQL, including authentication and isolation.
- Verify light/dark UI states and the complete register/login/logout flow.

The existing root `npm test` suite and `npm run build` passed before this checkpoint;
those checks validate the Vite prototype only. The new applications have not yet
passed their acceptance checks. Older documents describe the earlier prototype;
`docs/stratum-spec/` defines the new build direction.
