# Phase 2 — Overview and Diagnosis (about 1 week)

## Goal
Users see where money goes and what changed, with evidence and stated limitations.

## Tasks
1. `analytics/overview.py`, `analytics/diagnosis.py` and `analytics/cost_control.py` per `04-ANALYTICS.md` (KPIs, time series, breakdown, pareto, variance bridge, profit bridge, earned value and overrun flags).
2. Services and endpoints: `/overview`, `/diagnosis/pareto`, `/diagnosis/variance`, `/cost-control`.
3. Web chart wrappers in `components/charts/`: line/area trend, horizontal bar (pareto with cumulative line), waterfall (bridge). Shared theme, tabular numbers, accessible summaries, table toggle.
4. Overview page: KPI strip, trend, breakdown by entity and category, period selector in the URL.
5. Diagnosis page: pareto, variance bridge between two selectable periods, cost-control table (CPI, EAC, overrun status per site) when `has_plans`, findings list with method and limitation disclosure. Profit bridge only when `has_revenue`.
6. `lib/format.ts` with lakh/crore formatting and its unit tests.

## Acceptance criteria
- Variance bridge contributions sum exactly to the total change (test).
- Pareto shares sum to 1 and the 80 percent cut is correct on a hand-computed fixture.
- Cost-control metrics match a hand-computed fixture, and the planted overrunning sites in the synthetic dataset are flagged.
- All views have loading, empty, error and unavailable states; profit and cost-control views show the missing-data explanation on datasets without revenue or plans.
- Light and dark screenshots reviewed for every page.
- `make check` passes.

## Out of scope
Forecasting, anomalies, scenarios.
