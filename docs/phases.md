# Delivery phases

Six to seven weeks is a proposed sequence. Start the next phase when its exit gate passes; cut stretch scope first if capacity is limited. Data work gets two weeks because it is the most common source of delay.

| Phase | Target | Work and outputs | Exit gate | Depends on |
| --- | --- | --- | --- | --- |
| P0: Frame engagement and data | Weeks 1–2 | Retail problem, issue tree, data source decision (real with permission, else synthetic), KPI dictionary, fixtures | Data rights and minimum fields established; hand-calculated example agreed | None |
| P1: Data foundation | Week 3 | Managed backend setup, workspace membership and row-level security, CSV validation, immutable dataset publication, SQL aggregates, UI shell | Invalid imports cannot publish; KPI totals reconcile; workspace isolation passes | P0 |
| P2: Explain and outlook | Week 4 | Profit bridge, weekly series, naive baseline, one candidate forecast, temporal backtest, evidence cards | Reconciled change decomposition; leakage checks; performance shown against baseline | P1 |
| P3: Decide and report (core complete) | Week 5 | Scenario calculation, saved runs, deterministic report with PDF export, end-to-end flow, accessibility pass | Zero-change scenario matches baseline; upload-to-report flow passes; report figures match run evidence | P2 |
| P4: Release and present | Week 6 | Deployment, restore test, case study, demo script, short executive presentation | Release checklist complete; R01–R06 and R08–R10 evidenced; claims labeled correctly | P3 |
| P5: Stretch | Week 7 and later | Single-period inventory optimization; then optional AI narration, Power BI, Excel | Solver constraints and baseline comparison verified; stretch never delays the P4 release | P4 |

## Milestone evidence

- M0: source and license record (or permission note), sample data, KPI fixture.
- M1: import error examples, published dataset, reconciled totals, isolation test results.
- M2: backtest table, profit bridge, model limitations.
- M3 (core complete): scenario reconciliation, exported report, end-to-end recording, accessibility review.
- M4: live demo, reproducibility instructions, case study and test summary.
- M5 (stretch): solver feasibility report and input assumptions.

## Scope control

If P0 data quality slips, extend P0 by up to one week, then fall back to a smaller validated synthetic fixture. If a candidate forecast does not beat the baseline, ship the baseline with honest evaluation. If synchronous requests exceed the timeout, reduce series count or workload before adding infrastructure. Defer extra industries, integrations, segmentation, and elaborate visuals before reducing mathematical correctness or data isolation.
