# Verification strategy

## Required evidence

| Area | Meaningful checks | Requirement |
| --- | --- | --- |
| Ingestion | Broken headers, duplicate IDs, invalid dates, unknown SKUs, mixed currency, oversized payload, atomic rejection | R02 |
| Financials | Hand-calculated fixture; zero revenue; missing expenses; period boundaries; profit bridge reconciliation | R03–R04 |
| Forecasting | Time-order assertions; transformations fitted only on train; baseline comparison; zero-demand metric handling; insufficient history | R05 |
| Scenario | Zero-change identity; known arithmetic example; investment excluded from operating expenses; valid bounds; stored/UI parity | R06 |
| Optimization (stretch) | Budget and capacity invariants; small brute-force reference; no-purchase baseline; infeasible initial stock; time limit; nonnegative/integer purchases | R07 |
| Reports | Every number traces to evidence; compatible datasets only; PDF totals match API; provider failure fallback; overlapping benefits not summed | R08 |
| Run lifecycle | Retry/idempotency; request timeout stored as timed_out; no partial success; fixed dataset/version; repeatability | R09 |
| Authorization | Cross-workspace read/write/export/delete denial; expired artifact URLs; membership revocation | R01, R10 |

## Concrete financial fixture

Two sales lines: revenue 100 and 200; COGS 60 and 120. Variable operating expense 20; fixed operating expense 30. Expected revenue 300, COGS 180, gross profit 120, contribution 100, operating profit 70, operating margin 23.333…%. Round only at presentation boundaries. A zero-change scenario yields the same values; an upfront investment of 50 leaves operating profit at 70 and appears separately as cash outflow.

## End-to-end acceptance

Use the seeded fixture: choose workspace → import → inspect validation → publish → reconcile overview → run forecast → save scenario → export report (core), then run optimization when the stretch module exists. Verify persisted identifiers, report values, keyboard navigation, and recovery from a failed or timed-out run. Exercise unauthorized resource IDs with a second workspace, including direct database access under row-level security.

## Performance and release

Measure requirements.md targets against the declared reference workload, deployment resources, and concurrency. Store measured results with commit, dataset checksum, environment, and test date. Test backup restoration and a migration on a disposable environment before release. Do not mark a check passed without evidence. A model that loses to its baseline is a model-selection outcome, not a reason to conceal evaluation.
