# Analytics specification

All engines live in `app/analytics/`, one module each. They are pure functions: DataFrame in, typed result (Pydantic model or dataclass) out. Every stochastic function takes a `seed`. Amounts are floats inside analytics and rounded to two decimals at the API boundary.

Input DataFrame columns: `occurred_on` (datetime64), `entity`, `category`, `kind`, `amount`, `quantity`, `unit`.

## 1. Overview (`overview.py`)
- `kpis(df, period)` returns total cost, total revenue (if any), profit and margin (if revenue), and change versus the previous period of equal length.
- `time_series(df, freq, kind)` returns daily, weekly or monthly totals, zero-filled for gaps.
- `breakdown(df, by)` returns totals by `entity` or `category`.

## 2. Diagnosis (`diagnosis.py`)
- `pareto(df, by, kind="cost")` returns items sorted by amount with share and cumulative share; flags the smallest set reaching 80 percent.
- `variance_bridge(df, period_a, period_b, by)` returns, for each item, the change in amount between the two periods, sorted by absolute contribution, with the total change. Items present in only one period are included with zero in the other. Contributions sum exactly to the total change (tested).
- `profit_bridge(df, period_a, period_b)` requires revenue: revenue change, then cost change per category, ending at profit change.
- Each finding carries `evidence` (the numbers), `method` (one sentence) and `limitation` (for example "two periods only; association, not cause").

### Cost control (`cost_control.py`)
Requires `has_plans`. Per entity at an `as_of` date, using actual cost to date (AC), budgeted cost (BAC) and percent complete:
```
EV  = BAC × percent_complete
CPI = EV / AC
EAC = BAC / CPI            (when AC > 0 and percent_complete > 0)
VAC = BAC − EAC
```
An entity is flagged `overrun` when EAC exceeds BAC by more than a tolerance (default 5 percent), `at_risk` between 0 and the tolerance. With revenue, also return receipts to date versus contract value (cash position) and projected margin at completion. Each result states that percent complete is an estimate supplied with the data.

## 3. Forecasting (`forecasting.py`)
Target is a daily or weekly series of total cost, total revenue, or a single category. Weekly aggregation is used when history is under 120 days only if daily validation is unstable; default is daily.

Models, all behind one callable signature `fit_predict(train: Series, horizon: int) -> ndarray`:
| Name | Definition |
| --- | --- |
| `naive` | last observed value repeated |
| `seasonal_naive` | value from one period ago (period 7 for daily) |
| `moving_average` | mean of the last 7 observations |
| `linear_calendar` | linear regression on trend index and day-of-week dummies |
| `gradient_boosting` | scikit-learn `HistGradientBoostingRegressor` on lag and calendar features; add XGBoost only if it measurably beats this |

Validation: rolling-origin (expanding window). Initial training size at least 28 days, fixed horizon (default 14 days), step equal to the horizon, at most 8 folds. Metrics per model, aggregated across folds: MAE, RMSE, MASE (scaled by in-sample naive MAE, so it is defined when zeros exist). MAPE is reported only when no actual is zero.

Selection: lowest MAE across folds. If the best non-naive model does not beat `naive` on MASE, the result states "no model improved on the naive baseline" and forecasts with the baseline. Never hide this.

Intervals: empirical 10th and 90th percentile of out-of-fold residuals added to the point forecast, per horizon step when enough folds exist, pooled otherwise. Label as "empirical interval from validation residuals".

Output: per-model metrics table, chosen model, history, forecast with interval, fold-level errors for charting.

Seasonal models are enabled only when history covers at least two full cycles. On synthetic data, results show recovery of planted seasonality and are labelled so; real-world accuracy claims come from public data only.

## 4. Anomalies (`anomalies.py`)
Two detectors, results merged:
1. `robust_zscore(df)`: within each (entity, category) group with at least 14 records, score = 0.6745 × (x − median) / MAD. Flag when |score| ≥ 3.5.
2. `isolation_forest(df)`: features are amount, quantity (if present), implied unit price (if present), day-of-week, and the robust z-score. `contamination=0.02`, fixed `random_state`. Skip groups below the minimum size.

Each flag returns the record reference, which detector fired, a score, and a plain-language reason built from numbers ("amount is 4.1 times the median for Site B / Labour"). Sort by score. Provide a cap on returned flags (default 50).

Evaluation: on the synthetic dataset, precision and recall are computed against `ground_truth.csv` by a benchmark script. Report them as measured on injected anomalies, never as real-world detection rates.

## 5. Scenario Lab (`scenarios.py`)
Baseline is aggregated over a chosen period (default full history) and scaled to a stated horizon (default annualised). Each category has behaviour `variable` or `fixed` (from `category_settings`; default `variable`).

Assumptions: `price_change_pct`, `volume_change_pct`, `category_cost_change_pct` (map of category to percent), `fixed_cost_delta` (absolute amount).

```
revenue'        = revenue × (1 + price) × (1 + volume)
variable_cost'  = Σ variable_c × (1 + volume) × (1 + cost_change_c)
fixed_cost'     = Σ fixed_c × (1 + cost_change_c) + fixed_cost_delta
profit'         = revenue' − variable_cost' − fixed_cost'
```
Without revenue, only cost outputs are produced. Price and volume are independent inputs in v1; no elasticity is estimated.

Reference test (must pass): revenue 240, variable cost 153, fixed cost 68.4, price +5 percent, volume −2 percent, variable cost reduction 4 percent gives revenue 246.96, profit 34.62, margin 14.02 percent, profit change +16.02.

`sensitivity(baseline, assumptions, swing=0.10)` returns the profit change when each assumption moves ±10 percent alone, sorted for a tornado chart.
`compare(results)` lays saved scenarios side by side with deltas against baseline.

## 6. Optimisation (`optimization.py`)
SciPy only (`linprog` with HiGHS, `milp` if integrality is needed). Two problems, implemented fully. Each returns the plan, objective value, the baseline plan and objective, and the improvement.

**Budget allocation.** Channels with user-entered response segments (diminishing returns): each channel has ordered spend segments with decreasing marginal return. Variables are spend per segment; maximise total return; constraints: total spend ≤ budget, per-channel lower and upper bounds, segment capacity. Concavity guarantees segments fill in order, so the LP is exact. Baseline: equal split within bounds. Inputs are labelled "assumptions", never presented as measured.

**Workforce allocation.** Worker groups by skill and sites. Minimise Σ cost per day × allocated days; constraints: each site's requirement is met per skill, each group's capacity is not exceeded. This is a transportation problem, so the LP solution is integral for integer inputs. Group cost comes from data (average daily wage by skill); site requirements default to historical average headcount and can be overridden. Baseline: historical allocation cost. Requires wage differences by group to produce savings; report "no improvement possible" honestly.

Stretch (only if all phases finish early): EOQ and safety stock for materials with quantity data.

## 7. Risk (`risk.py`)
`monte_carlo(df, horizon_days, simulations=10_000, seed, budget=None)`:
- Build a daily history matrix (days × category) of cost, plus revenue if present.
- Each simulation draws `horizon_days` historical days with replacement (bootstrap by day, which preserves same-day correlation between categories) and sums them.
- Output: mean, P5, P50, P95, probability of exceeding `budget`, probability of loss (if revenue), and histogram bins for charting.
- State the sample size used and warn when history is under 90 days that tails are poorly estimated.

## 8. Reports (`reports/`)
PDF (reportlab): title, dataset and date range, data quality summary, key findings from diagnosis, forecast with baseline comparison, anomalies summary, saved scenarios, risk summary, assumptions and limitations. Excel (openpyxl): one sheet per section with real formulas for scenario outputs where practical. Reports contain only numbers the engines produced.

## Testing requirements
- Hand-computed fixtures for pareto, variance bridge (sum equals total change), scenario reference case, Monte Carlo with a degenerate history (constant days gives a point mass), optimisation on a tiny problem with a known optimum.
- Property checks: shares sum to 1, bridge contributions sum to total, optimiser objective is never worse than baseline.
- Forecasting: assert no look-ahead (fold training data ends before its validation window) and that results are identical for the same seed.
