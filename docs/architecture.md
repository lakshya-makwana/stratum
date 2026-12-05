# Proposed architecture

## Components

```mermaid
flowchart LR
  U[Analyst] --> W[React web client]
  W -. sign-in .-> S[Managed auth]
  W --> A[FastAPI service]
  A --> D[(PostgreSQL with row-level security)]
  A --> O[(Private object storage)]
  A -. optional, later .-> L[AI provider]
```

The API owns authorization, validation, run creation, and result access. Imports, forecasts, scenarios, and reports run inside the API request under explicit time budgets. The database owns structured records and immutable run metadata. Object storage holds private uploads and generated artifacts. UI code never contains service-role credentials or provider secrets.

No queue or worker is part of the MVP. If a measured workload cannot fit the request timeout after reducing series count and data size, introduce a worker then, and record the decision.

## Proposed stack

React, TypeScript, and Tailwind for the interface; Python and FastAPI for the API; a managed backend (Supabase proposed) for PostgreSQL, authentication, and private storage; Pandas/NumPy and SQL for transformations; a simple statsmodels candidate for forecasts; SciPy or OR-Tools for the stretch optimizer; Recharts for UI charts. These are proposed choices and are not compatibility-verified dependency selections. Resolve maintained versions from official documentation at implementation time and lock them.

Do not add Prophet, XGBoost, multiple chart libraries, a queue, or Power BI to the runtime merely because the source lists them. Introduce a model only when evaluation supports it. Power BI is a companion deliverable.

## Data and run flow

1. Authenticate the user and resolve workspace membership.
2. Upload the CSV bundle to a private path and validate in staging within the request; show actionable errors.
3. Publish the dataset atomically, recording checksums and schema version.
4. Build deterministic aggregates and a coverage manifest.
5. Execute analytical runs synchronously against a fixed dataset version.
6. Store method version, parameters, seed where applicable, output, and evidence references in one transaction.
7. Build reports from persisted runs, not independently recomputed UI values.

## Reliability

Use idempotency keys for run and report creation. Enforce a per-request deadline; a run that exceeds it is stored as timed_out and exposes no partial result as complete. Wrap run persistence in a transaction so failures leave no half-written evidence. Read-only queries cannot mutate historical outputs.

## Module boundaries

Separate ingestion, finance, forecasting, scenario, optimization (stretch), reporting, and authorization modules. Finance calculations and solver inputs are pure domain functions where feasible. Provider adapters, if added later, accept a constrained evidence object and any AI output is validated before it enters the report.
