# Stratum case study

## Problem

A contractor sees costs rise across sites. Which categories account for the movement, which projects are over budget, and how would a different allocation change the projected cost? Stratum keeps observed transactions, forecasts and user assumptions separate so an analyst can explain each answer.

## Data and method

The operations dataset is synthetic and modeled on a contractor operations schema. A seeded generator produces attendance, wage changes, purchases, contracts, progress and receipts. An adapter joins wages by effective date and preserves worker skills for planning. The public UCI retail sample is a separate sales-only workspace. Public M5 unit sales provide the forecasting benchmark.

Forecasts use rolling validation with a last-value baseline. Anomaly evaluation compares merged robust z-score and isolation forest flags with injected labels. Project control compares estimated cost at completion with planted budgets. HiGHS solves bounded piecewise budget allocation and skill-specific transportation problems. Risk samples whole observed days with replacement.

## Results

| Evidence | Measurement | Interpretation |
| --- | --- | --- |
| [Public M5](results/forecast.csv) | Gradient boosting MAE 23.06 units and MASE 0.710 versus naive 35.10 and 1.081 | Aggregate of the first 100 item-store series, 8 rolling folds, 14-day horizon |
| [Synthetic anomalies](results/anomalies.csv) | 246 of 326 injected records found among 447 flags, precision 55.03%, recall 75.46% | Review remains necessary |
| [Synthetic cost control](results/control.json) | Both planted overruns found across 7 sites at 5% tolerance | End-of-history check, not an early-warning score |
| [Synthetic budget assumptions](results/planning.json) | Modeled return rose from 300 to 320 on a budget of 100 | Compared with a bounded equal split |
| [Synthetic staffing](results/planning.json) | Historical daily cost ₹18,003.01 versus modeled ₹15,245.51 | Same skill demand, fractional average worker-days |
| [Synthetic risk](results/planning.json) | 10,000 simulations of 30 days in 0.0054 seconds on 20,689 records and 717 observed days | Single local engine run excluding SQL and network time |
| [Verification](results/verification.json) | 42 API tests, 95.41% API coverage, 9 web unit tests and 11 browser tests | Local run with PostgreSQL and Chromium |

## Limits and next steps

The generated overrun and anomaly labels measure recovery of injected behavior. The modeled staffing reduction assumes crew mobility and excludes travel, shift rules and contractual costs. It is not a client result or realized saving. Daily resampling omits sequences of weather and work stoppages. Next, validate transfer costs and availability with a consenting operator, then evaluate early warnings on held-out periods.

## Reproduce

From the API directory run the following after installation. The forecast benchmark downloads public M5 data on its first run.

```sh
.venv/bin/python -m scripts.benchmark_forecast
.venv/bin/python -m scripts.benchmark_anomalies
.venv/bin/python -m scripts.benchmark_control
.venv/bin/python -m scripts.benchmark_optimization
```
