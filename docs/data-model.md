# Data contracts and model

## Common conventions

One workspace uses one ISO currency code. Store money as decimal values with defined currency precision, quantities as nonnegative numeric values, and business dates as dates; store system timestamps in UTC. Negative quantities require an explicit returns model and are rejected in the MVP. CSV headers use snake_case, UTF-8 encoding, ISO dates, and a decimal point without currency symbols. IDs are strings, not numbers.

## CSV bundle: proposed schema

| File | Required columns | Key and rules |
| --- | --- | --- |
| products.csv | sku, name, category, storage_units_per_unit | Unique sku; storage coefficient positive |
| sales.csv | sale_line_id, date, sku, quantity, net_revenue, cogs | Unique sale_line_id; known sku; positive quantity; revenue and COGS nonnegative |
| expenses.csv | expense_id, date, category, amount, cost_behavior | Unique expense_id; amount nonnegative; cost_behavior fixed or variable; exclude COGS |
| inventory.csv | snapshot_date, sku, on_hand, unit_purchase_cost | Unique date/sku; all values nonnegative; cost must be positive for optimization |

net_revenue excludes indirect taxes and is after discounts. cogs is the historical cost of the sold units on that line, not the current purchase quote. expenses exclude inventory purchases already represented in COGS and exclude capital expenditure. Depreciation may be included only as an explicit operating expense category. Financial diagnostics are operating estimates, not net income.

Optional metadata: dataset name, source, license, currency, business timezone, observation start/end, and whether all dates in that observation window are captured. Require an explicit completeness declaration before turning absent sales dates into zeros.

## Coverage gates

Sales and expenses support operating diagnostics only when their coverage overlaps and expense completeness is confirmed. Forecasting requires sales coverage and sufficient history. Optimization additionally requires stock snapshots, current unit purchase costs, storage coefficients, and user-supplied budget/capacity. Missing modules are disabled with reasons. Cash-flow forecasting remains out of scope without payment timing, receivables, and payables.

## Persistent entities

| Entity | Main fields and relationships |
| --- | --- |
| users | id, external_auth_subject (the managed auth user ID) |
| workspaces | id, name, currency, business_timezone |
| memberships | user_id, workspace_id, role; unique pair |
| datasets | id, workspace_id, version, status, schema_version, source_metadata, checksums, created_at |
| imports | id, workspace_id, dataset_id, status, validation_summary, private_object_keys |
| products/sales/expenses/inventory | dataset_id plus the corresponding CSV fields |
| analytical_runs | id, workspace_id, dataset_id, kind, status, parameters, method_version, result, warnings, created_at |
| evidence | id, run_id, metric_key, value, unit, period, source_filter, calculation_version |
| reports | id, workspace_id, dataset_id, run_ids, status, artifact_key, generated_at |

Enable database row-level security on every workspace-scoped table, keyed on membership. All referenced runs and datasets must belong to the report's workspace. Index dataset/date, dataset/sku/date, and workspace/created_at where used. Apply uniqueness within dataset boundaries, foreign keys for SKU references, and database constraints for valid states.

## Lifecycle and lineage

Import states: uploaded → validating → invalid or ready_for_review → published; validation runs inside the upload request. Publication creates an immutable dataset version. Corrections create a new version. Analytical states: running → succeeded, failed, or timed_out (runs are synchronous, so there is no queued or cancelled state). An optimizer may succeed with solution_status feasible or optimal; an infeasible result has no recommended allocation. Dataset deletion removes dependent artifacts through an authorized, audited workflow. Historical result objects remain immutable while retained.
