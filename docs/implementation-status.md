# Historical website implementation status

This file describes the November React/Vite prototype. The new build follows [stratum-spec](stratum-spec/README.md); current implementation evidence is in [foundation-status.md](foundation-status.md).

Updated 28 November 2026. The 16 Markdown files from stratum-docs-v2.zip are the current planning specification. They are preserved as supplied. Their planning checklists are not claims of completed implementation.

## Current slice

A React/TypeScript browser website exists with synthetic retail records, KPI reconciliation, category performance, a profit bridge, a scenario planner, a simple demand exploration screen, CSV validation/preview, and an executive brief. Financial values are calculated in integer paise. User data stays in memory.

## Release requirement coverage

| Requirement | Current evidence | Remaining for core release |
| --- | --- | --- |
| R01 workspace/data version | One browser workspace and dataset identifier | Managed auth, workspace creation, durable dataset versions |
| R02 CSV validation | Bounded ledger upload, row errors, preview, atomic state replacement | Full products/sales/expenses bundle, relational validation and server publication |
| R03 business health | Golden financial fixture and live KPI screens | Server aggregates, complete coverage contract, reference workload measurement |
| R04 profit bridge | Tested mutually exclusive change decomposition | Persisted evidence and comparable-period policy |
| R05 demand outlook | Browser forecast exploration and history gates | Weekly category/top-SKU series, candidate model and spec-aligned backtest |
| R06 scenario | Tested deterministic equations and responsive controls | Persist immutable scenario runs and method metadata |
| R07 inventory | Not implemented; stretch only | Begin only after the v2 core release gate |
| R08 report | Deterministic live brief, Markdown export, print/PDF stylesheet | Saved evidence selection and server-generated PDF artifact |
| R09 saved runs | Not implemented; inputs reset on reload | Managed persistence, idempotency, deadline and immutable run envelopes |
| R10 isolation | No shared data or backend in this local slice | Managed auth, RLS, application checks, cross-workspace denial tests |

## Architectural alignment

The website-first request sets the current implementation order. No queue, worker, AI provider, optimizer, Power BI, or Excel asset is being built. Next backend phase should use synchronous FastAPI and managed auth/PostgreSQL/private storage as described in v2. No cloud provisioning or access change has been performed.

## Temporary website contracts

The initial browser slice accepts a single retail ledger, documented in its Data sources screen, with a 50 MB/50,000-row browser limit. The v2 server bundle and limits remain the intended release contract. Calendar years are used, not fiscal-year labels. Expense completeness is an explicit owner assertion, not an automated audit. These temporary differences must not be represented as meeting the full v2 core gate.
