# Analytical methodology

## Financial definitions

For a selected period: revenue = sum(net_revenue); COGS = sum(cogs); gross profit = revenue − COGS; variable operating expense = expenses marked variable; fixed operating expense = expenses marked fixed; contribution = gross profit − variable operating expense; operating profit = contribution − fixed operating expense. Margin = profit / revenue only when revenue > 0; otherwise show unavailable. Growth uses comparable periods and is unavailable when the prior-period denominator is zero.

Use the same definitions in API, charts, reports, and companion assets. Exclude tax and financing effects unless added in a future specification. Do not label operating profit as net profit or profit as cash flow.

## Profit diagnosis

Start with a MECE issue tree: revenue, COGS, variable operating expense, fixed operating expense. Operating-profit change = Δrevenue − ΔCOGS − Δvariable_expense − Δfixed_expense. This bridge must reconcile exactly at currency precision. Product/category drilldowns and Pareto rankings identify concentrations; they do not establish causality. A later price/volume/mix bridge requires a separately specified decomposition and interaction policy.

## Demand forecasting

Aggregate quantity per complete business week for product categories and a capped number of top SKUs (proposed: up to 20 by revenue), so the backtest fits a synchronous request. Use only historical information available at the forecast origin. Begin with last-observation and, when at least two seasonal cycles exist, seasonal-naive baselines. Add exactly one candidate (for example, exponential smoothing); do not build a model zoo. Proposed minimum: 26 complete weeks for a four-week nonseasonal forecast, including at least three four-week holdout folds. Annual weekly seasonality requires at least 104 complete weeks. Sparse or all-zero series may use a baseline or be marked unsupported.

Use expanding-window backtesting with a four-week horizon and fit preprocessing inside each training fold. Report MAE and WAPE = sum(abs(actual − prediction)) / sum(actual), with WAPE unavailable when actual total is zero. Compare on identical folds and show per-SKU metrics as well as an aggregate. Candidate selection uses historical validation only. If the candidate does not improve WAPE without material MAE regression, retain the baseline. Record results rather than promise an accuracy level.

Intervals, if added, must be evaluated for holdout coverage. Without calibrated intervals, show point forecasts and explicit uncertainty limitations. Stockouts can censor observed demand; flag this and avoid interpreting sales forecasts as unconstrained demand.

## Scenario equations

For a fixed horizon, use baseline revenue R, COGS C, variable operating expense V, and fixed operating expense F. User assumptions: volume change q, price change p, unit COGS change c, variable cost-rate change v, fixed expense reduction f, and added recurring expense A.

R' = R(1+q)(1+p); C' = C(1+q)(1+c); V' = V(1+q)(1+v); F' = F(1−f)+A. Scenario operating profit = R'−C'−V'−F'. Validate q,p,c,v > −1, 0 ≤ f ≤ 1, and A ≥ 0. The model assumes specified volume independent of price; it does not estimate elasticity. Display every assumption.

Investment I is a separate upfront cash outflow, not an immediate operating expense. Do not compute cash ROI from operating-profit deltas alone. Optional NPV requires explicit incremental after-cost cash flows CF_t, discount rate r, and timing: NPV = −I + Σ CF_t/(1+r)^t. ROI and payback remain unavailable unless the required cash-flow assumptions are supplied. Do not annualize a short-period saving without an explicit recurrence assumption.

## Inventory allocation model (stretch module)

Build only after the core release. Single-horizon illustrative purchase model. For SKU i: starting stock s_i, forecast demand d_i, purchase cost c_i, net selling price p_i, storage coefficient a_i. Decision variables: integer purchase x_i ≥ 0, expected fulfilled units y_i ≥ 0, residual stock z_i ≥ 0. Constraints: y_i ≤ d_i; y_i ≤ s_i+x_i; z_i=s_i+x_i−y_i; Σc_i x_i ≤ budget B; Σa_i(s_i+x_i) ≤ capacity K. Forecast demand may be fractional; fulfilled units remain continuous expected values.

Maximize Σ(p_i−c_i)y_i − Σh_i z_i, where h_i is an explicit nonnegative holding-cost assumption. Existing stock is valued at replacement cost for this comparative model; historical accounting profit is separate. Purchase cash outlay is reported separately, avoiding double-counting purchases as both full expense and COGS. Compare with a feasible user policy or no-purchase baseline under identical assumptions. Never compare against an infeasible baseline without labeling it.

Report feasibility, solver status/gap when available, horizon, assumptions, stockout units, remaining budget, storage usage, and modeled objective delta. Benefits from scenario and optimization runs may overlap; never add them without an integrated reconciliation.

## Recommendations and AI

Each recommendation contains evidence IDs, a proposed action, owner role, expected mechanism, implementation cost, modeled benefit range or explicit point estimate limitation, risks, and review date. Rank transparently by impact, confidence, effort, and constraints; disclose weights if scoring is used. Optional AI receives verified evidence and cannot invent causes, figures, or outcomes. A deterministic report is the fallback.
