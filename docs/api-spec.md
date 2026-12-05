# Proposed API contract

Base path: /api/v1. JSON responses use snake_case. Decimal monetary values are serialized as strings. Dates are ISO 8601. Every endpoint validates workspace membership server-side. Provider credentials never pass through the client.

All operations are synchronous: the response contains the finished result or a clear failure. There is no job polling in the MVP.

| Method and path | Tier | Purpose | Result |
| --- | --- | --- | --- |
| POST /workspaces | Core | Create a workspace | 201 workspace |
| GET /workspaces/{wid}/datasets | Core | List authorized dataset versions | 200 paginated items |
| POST /workspaces/{wid}/imports | Core | Upload bounded multipart CSV bundle and metadata; validate in the request | 201 import_id, status, coverage, row errors |
| GET /workspaces/{wid}/imports/{iid} | Core | Re-read validation status and row errors | 200 status, coverage, errors |
| POST /workspaces/{wid}/imports/{iid}/publish | Core | Publish reviewed valid data | 201 dataset_id, version |
| GET /workspaces/{wid}/datasets/{did}/health | Core | KPIs and profit bridge | 200 evidence-bearing metrics |
| POST /workspaces/{wid}/runs | Core | Execute a forecast or scenario (optimization is stretch) | 201 run envelope with result, or a failed/timed_out status |
| GET /workspaces/{wid}/runs/{rid} | Core | Read a saved run and its immutable result | 200 run envelope |
| POST /workspaces/{wid}/reports | Core | Generate a report from compatible run IDs | 201 report metadata |
| GET /workspaces/{wid}/reports/{rid} | Core | Read report metadata and an authorized expiring download URL | 200 metadata and URL |
| DELETE /workspaces/{wid}/datasets/{did} | Core | Delete a dataset and dependent artifacts under the retention policy | 204 |

## Run request

```json
{
  "dataset_id": "ds_demo_v1",
  "kind": "scenario",
  "parameters": {
    "start_date": "2025-01-01",
    "end_date": "2025-12-31",
    "volume_change": "0.10",
    "price_change": "0.00",
    "unit_cogs_change": "0.00",
    "variable_rate_change": "0.00",
    "fixed_expense_reduction": "0.05",
    "added_recurring_expense": "0.00",
    "upfront_investment": "300000.00"
  }
}
```

Use an Idempotency-Key header on run and report creation. Reuse with identical input returns the original resource; conflicting input returns 409. Forecast parameters include series selection (category or SKU list) and horizon_weeks. Optimization parameters (stretch) include stock snapshot date, horizon, budget, capacity, and holding-cost assumptions; source prices and costs must be identified.

## Result envelope

Include id, workspace_id, dataset_id, kind, status, method_version, parameters, created_at, completed_at, warnings, evidence_ids, and result. result is absent unless status is succeeded. Forecast results contain origin, horizon, points, baseline/candidate metrics, and selected method. Scenario results contain baseline, scenario, deltas, and assumptions. Optimization results (stretch) contain solution_status, allocations, constraints, objective, baseline_objective, and gap if supported.

## Filters, errors, and limits

KPI endpoints accept inclusive start_date/end_date and optional SKU/category filters, echoed in the response. Reject invalid or unsupported ranges. Proposed upload limit: 50 MB total and 50,000 sales rows; validate during streaming and return 413 on overflow. Lists use a stable cursor and limit default 25, maximum 100.

Error envelope: {"error":{"code":"INVALID_DATA","message":"Import contains invalid rows","details":[],"request_id":"..."}}. Use 401 unauthenticated, 403 unauthorized workspace action, 404 inaccessible or missing resource, 409 invalid lifecycle/conflicting idempotency, 422 invalid input/unsupported analytical coverage, 429 throttling, 504 request deadline exceeded, and 500 unexpected failure. Infeasible optimization is an analytical outcome, not a fabricated success or an HTTP server error.
