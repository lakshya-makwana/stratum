# Deployment and operations plan

## Environments

Local: web client, API, and a local or hosted development project of the managed backend (PostgreSQL, auth, private storage). Staging: same logical components with synthetic fixtures. Production/demo: hosted web client, hosted API, and the managed backend. Provider names such as Vercel, Supabase, and Neon are proposals; confirm that the API host supports the request timeout needed by the longest synchronous run, plus cost and data location.

## Configuration contract

Document DATABASE_URL, the managed backend's URL and keys (service-role keys stay server-side only), AUTH_ISSUER/AUTH_AUDIENCE, STORAGE_BUCKET, API_ALLOWED_ORIGINS, upload limits, request deadline, retention settings, and optional AI provider configuration. Validate required settings at startup. Supply an .env.example with placeholders during implementation. No working credentials belong in these documents.

## Release process

- [ ] Pin dependencies and run appropriate build, type, unit, integration, and end-to-end checks.
- [ ] Apply migrations on staging; seed the demo dataset.
- [ ] Verify workspace isolation (including row-level security), private storage, request limits, and redacted errors.
- [ ] Record performance measurements and model evaluation.
- [ ] Back up the database; test restoration and artifact access.
- [ ] Deploy the API compatible with the new schema, then the web client.
- [ ] Smoke-test upload, KPI, run completion, and report export.
- [ ] Record version, known limitations, and rollback steps.

## Health and observability

Provide an API liveness/readiness check. Track failed or timed_out runs, import rejection rates, request durations, and report failures. Attach request and run IDs to logs. Alert thresholds are deployment decisions; establish them after measuring the reference workload. An AI outage, if AI is ever enabled, must preserve deterministic analytics and reporting.

## Recovery

Use additive migrations where possible. Roll back application versions only when schema compatibility is known. Restore backups into a separate instance first and verify totals, memberships, run references, and artifacts. Safe retries rely on idempotency keys. Record recovery evidence and actual recovery time before claiming an availability or recovery objective.

## Cost controls

Bound upload size, forecast series count, solver runtime (stretch), and report retries. Cache results by immutable dataset and parameters. Make optional AI opt-in with a configurable usage ceiling. Record measured infrastructure costs; no budget has been specified yet.
