# Stratum — build specification

Stratum is a universal cost and profit decision engine. A user uploads (or connects) operational data, and the platform explains what happened, flags what is unusual, forecasts what comes next, simulates decisions, optimises allocations and quantifies risk. Every number comes from deterministic code, never from a language model.

This folder is the single source of truth for building it. Read in this order:

| Order | File | Purpose |
| --- | --- | --- |
| 1 | `AGENT.md` | Working rules. Read before every session. |
| 2 | `01-PROJECT.md` | What is being built, scope, non-goals, honesty rules. |
| 3 | `02-ARCHITECTURE.md` | Stack, repo layout, database, API surface. |
| 4 | `03-DATA.md` | Canonical schema, ingestion, synthetic dataset generator, public datasets. |
| 5 | `04-ANALYTICS.md` | Exact specification of every analytical engine. |
| 6 | `05-BACKEND.md` | Backend code standards. |
| 7 | `06-FRONTEND.md` | Frontend and UI/UX standards. |
| 8 | `phases/PHASE-0..6.md` | Ordered build plan with acceptance criteria. |

Work one phase at a time. A phase is done only when every acceptance criterion in its file passes.
