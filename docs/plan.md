# Implementation plan

## Execution approach

Build vertical slices so every milestone is demonstrable. Proposed repository layout: apps/web, apps/api, packages/contracts, data/demo, tests/fixtures, and docs. There is no worker app; long computations run inside API requests under time budgets. This documentation package does not create that implementation.

## P0 — Define a credible business case (weeks 1–2)

- [ ] T01 Define the retail owner's decision, analysis horizon, and profit issue tree.
- [ ] T02 Decide the data source: a real small business with permission and anonymization, or a licensed/synthetic dataset. Record fields, provenance, and gaps. Decide by end of week 2.
- [ ] T03 Create a tiny reconciled fixture and a larger reproducible demo generator.
- [ ] T04 Finalize KPI definitions and decide which analyses the available data supports.

## P1 — Deliver upload-to-KPI slice (week 3)

- [ ] T05 Scaffold web and API projects; create the managed backend project (auth, PostgreSQL, storage); lock dependencies.
- [ ] T06 Add workspace membership, row-level security policies, migrations, and cross-workspace denial tests.
- [ ] T07 Implement staged CSV parsing, validation reports, preview, and atomic publication.
- [ ] T08 Implement financial aggregates with coverage warnings and golden-fixture tests.
- [ ] T09 Build upload, dataset status, and business overview screens.

## P2 — Deliver evidence and outlook (week 4)

- [ ] T10 Add period comparison and a mathematically reconciled profit bridge.
- [ ] T11 Aggregate weekly demand for categories or top SKUs; distinguish missing observations from zero demand.
- [ ] T12 Implement naive/seasonal baselines, one candidate model, and rolling backtests.
- [ ] T13 Display actuals, forecasts, evaluation metrics, limitations, and evidence IDs.

## P3 — Deliver decision and report slice (week 5, core complete)

- [ ] T14 Implement deterministic scenario equations with explicit cost/investment assumptions.
- [ ] T15 Persist reproducible runs and build scenario controls with baseline-versus-scenario comparison.
- [ ] T16 Generate the deterministic executive report and downloadable PDF with evidence appendix.
- [ ] T17 Complete keyboard support, loading/empty/error states, and the upload-to-report end-to-end test.

## P4 — Release and present (week 6)

- [ ] T18 Deploy, apply migrations, configure secrets, and test backup restoration.
- [ ] T19 Measure quality targets and document performance, model, and data limitations.
- [ ] T20 Prepare the case study, a short executive presentation, screenshots, and the five-minute demo.

## P5 — Stretch (week 7 and later, only after T20)

- [ ] T21 Implement single-period purchase optimization with budget, storage, stock, and demand constraints.
- [ ] T22 Handle infeasible, timeout, and failed solver results; build the allocation screen and baseline comparison.
- [ ] T23 Optional: AI narration after evidence validation and a provider-data decision.
- [ ] T24 Optional: Power BI and Excel companion assets from the same verified outputs.

## Working rules

Complete T01–T04 before treating the schema as fixed. Complete T08 before forecasting or financial impact claims. T16 depends on persisted analytical evidence. T21 depends on validated stock, costs, and forecast inputs, and must not start until T20 is done. For each task, record its requirement IDs, validation evidence, and unresolved limitations in the implementation pull request or task record. Keep unfinished work unchecked.

## First build session

Start with T01–T03: define the retail case, create a small fixture with manually calculated totals, and prove the data contains the inputs needed for the chosen decisions. Then scaffold the upload-to-KPI slice.
