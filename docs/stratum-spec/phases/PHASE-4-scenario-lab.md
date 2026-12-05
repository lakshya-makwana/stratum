# Phase 4 — Scenario Lab (about 1 week)

## Goal
Interactive what-if analysis with saved, comparable scenarios.

## Tasks
1. `analytics/scenarios.py`: baseline aggregation, scenario calculation, sensitivity, comparison per `04-ANALYTICS.md`.
2. Tests, including the reference case (revenue 240, variable 153, fixed 68.4, +5 percent price, −2 percent volume, −4 percent variable cost gives revenue 246.96, profit 34.62, margin 14.02 percent, change +16.02).
3. Endpoints: simulate (stateless), save, list, delete scenarios.
4. Web: controls panel (sliders with numeric inputs, per-category cost change, fixed cost delta, reset), result panel with baseline versus scenario, tornado sensitivity chart, saved scenario table with side-by-side comparison. Debounced updates, deltas highlighted.
5. Cost-only mode when `has_revenue` is false: revenue controls hidden with an explanation.

## Acceptance criteria
- Reference case passes exactly.
- Saving, reloading and comparing three scenarios works; deleting one updates the comparison.
- Sensitivity ordering matches a hand calculation on a fixture.
- Interactions have no layout shift; reduced-motion respected.
- `make check` passes.

## Out of scope
Price elasticity estimation, multi-period scenarios.
