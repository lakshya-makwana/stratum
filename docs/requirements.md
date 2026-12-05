# Product requirements

## Scope tiers

- Core: R01–R06, R08–R10. The product is complete when these pass.
- Stretch: R07. Built only after the core is released.

## MVP scope

| ID | Tier | Requirement | Acceptance criterion |
| --- | --- | --- | --- |
| R01 | Core | Create workspace and choose demo or upload | Every result belongs to one workspace and dataset version; synthetic badge appears on synthetic data |
| R02 | Core | Validate CSV imports | Missing fields, invalid dates, duplicate keys, missing references, and inconsistent currency produce row-level errors; invalid data is not published |
| R03 | Core | Business health | Sales, COGS, contribution, expenses, and operating profit reconcile with a hand-calculated fixture and expose period and coverage |
| R04 | Core | Diagnose change | Period comparison decomposes operating-profit movement into mutually exclusive components that sum to the total change |
| R05 | Core | Simple demand outlook | Time-ordered backtest compares one candidate with a naive baseline on category or top-SKU series; insufficient histories return an explained unsupported state |
| R06 | Core | Simulate a decision | Baseline and scenario show assumptions, horizon, changed revenue/costs, operating-profit delta, and investment cash outflow separately |
| R07 | Stretch | Optimize inventory | Solver reports objective, constraints, feasibility, recommended quantities, baseline comparison, and unfilled demand |
| R08 | Core | Produce report | Export includes data version, period, methods, evidence IDs, limitations, prioritized actions, and implementation steps |
| R09 | Core | Preserve runs | Saving a run retains inputs, data version, method version, outputs, warnings, and status |
| R10 | Core | Protect workspace data | One user cannot read, mutate, or export another workspace's data through identifiers or file URLs; enforced by database row-level security and application checks |

## Quality targets: proposed, to measure

Reference fixture: 20,000 sales rows, 50 SKUs, 104 weeks, on a documented deployment. Because processing is synchronous, every request must fit inside the hosting request timeout:

- Import validation plus KPI aggregation within 15 seconds.
- Cached KPI API responses p95 below 1 second over 100 measured requests.
- Saved scenario calculation within 2 seconds.
- Forecast backtest for the selected series within 20 seconds.
- Optimization (stretch) has a 30-second budget and returns an explicit timeout or feasible incumbent status.

These are initial engineering targets, not measured claims. If a target cannot be met synchronously, reduce the reference workload or series count before adding a worker.

Screens must support keyboard operation, labeled fields, readable contrast, and explicit loading, empty, partial, and failure states. Never silently replace missing values with zero.

## Optional after the core release

Inventory optimization (R07), AI-assisted report narrative, Power BI dashboard, Excel financial model, customer segmentation, anomaly flags, and sensitivity simulations. Core report export remains usable without an AI provider.

## Definition of done

Each requirement has implementation evidence, validation results, and a visible user outcome. Core completion requires R01–R06 and R08–R10, documented known limitations, a repeatable demo, and deployment checks. Stretch and optional features never substitute for a missing core acceptance criterion.
