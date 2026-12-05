# Risks, assumptions, and decisions

## Proposed defaults

| ID | Decision | Reason | Revisit when |
| --- | --- | --- | --- |
| D01 | Retail is the first domain | Matches the main source example and coherent sales/inventory analysis | A permitted, complete contracting dataset is selected |
| D02 | Core = diagnosis, scenarios, report; simple forecasting; optimization is stretch | Keeps consulting value and feasibility for a solo build | Core release gate passes |
| D03 | Deterministic calculations; optional AI narration | Makes outputs reproducible and auditable | Never delegate financial calculation to narration |
| D04 | CSV and one currency | Bounds ingestion complexity | A specific integration or currency requirement exists |
| D05 | Weekly four-week forecast on categories or top SKUs | Clear temporal evaluation that fits a synchronous request | Data supports another justified horizon |
| D06 | Six-to-seven-week estimate with two weeks for data | Data work is the usual delay | Actual capacity and data quality are known |
| D07 | No queue or worker; synchronous API with time budgets | Removes infrastructure with little consulting value | Measured workload cannot fit the request timeout |
| D08 | Managed backend for auth, PostgreSQL, and storage; row-level security required | Reduces build effort and strengthens isolation | A provider constraint blocks it |
| D09 | Power BI, Excel, and AI narration deferred | Protects the core schedule | Core release gate passes |
| D10 | Real small-business engagement preferred over synthetic data | Produces stronger portfolio evidence | No permission by end of week 2 |

These are planning choices, not user-confirmed technology or business constraints.

## Open decisions

- [ ] Dataset: real with permission, synthetic, or public; source/license, completeness, and time coverage. Decide by end of week 2.
- [ ] Available weekly effort and desired completion date.
- [ ] Final framework/package versions, solver (stretch), authentication provider, and hosting providers.
- [ ] Hosting budget, data region, and actual retention/backup policy.
- [ ] Inventory economics (stretch): holding costs, stockout treatment, capacity units, and whether procurement lead times require a later multi-period model.
- [ ] Whether the stretch optimizer and deferred AI, Power BI, and Excel assets justify their effort after the core release.
- [ ] Whether a later contracting adaptation should replace or extend retail.

## Risk register

| Risk | Effect | Mitigation and trigger |
| --- | --- | --- |
| Incomplete expense or inventory data | Misleading margins and allocations | Coverage gates; disable unsupported outputs |
| Time leakage or stockout-censored sales | Inflated forecast performance | Temporal validation and explicit stockout limitations |
| Unrealistic scenario assumptions | Overstated benefits | Visible equations, sensitivity review, separate projections |
| Overlapping savings | Double counting | Do not sum independent benefits without reconciliation |
| Solver infeasibility (stretch) | Unusable recommendation | Explicit constraint diagnostics and no fabricated allocation |
| Synchronous request exceeds hosting timeout | Failed imports or runs | Cap series count and data size; store timed_out; add a worker only if measurement demands it |
| Real-business data permission falls through | Delay in data work | Decide by end of week 2; fall back to a documented synthetic generator |
| AI fabricates a business cause | False executive narrative | Evidence validation and deterministic fallback |
| Scope exceeds solo capacity | Incomplete portfolio | Cut stretch scope first; use phase exit gates |
| Private business data exposure | Harm to data owner | Permission, minimization, access tests, private storage |
| Attractive but unvalidated hiring story | Unsupported claims | Evidence ledger and explicit synthetic/projected labels |

## Change log

28 November 2026: created initial documentation from the shared conversation. No implementation has started in this package. Record future material decisions with date, rationale, alternatives, and affected documents.

28 November 2026 (revision 2): trimmed scope after review. Core is diagnosis, scenarios, and report; forecasting simplified; optimization moved to stretch; queue and worker removed; managed backend adopted; Power BI, Excel, and AI deferred; phases reorganized around a core-complete gate; data decision deadline set to end of week 2. Alternatives considered: keeping the full six-module build (rejected as too large for solo capacity) and keeping a worker (rejected until measurement shows need). Affected documents: all.

28 November 2026 (owner adjustment): upload byte cap raised to 50 MB. The synchronous request budgets and 50,000-sales-row server cap still apply; browser validation runs in a cancellable Web Worker with a separate 50,000-total-row limit. This browser worker does not introduce a server queue or worker service.
