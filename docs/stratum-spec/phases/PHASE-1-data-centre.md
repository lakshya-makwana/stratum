# Phase 1 — Data Centre and synthetic data (about 2 weeks)

## Goal
Any supported file, or the synthetic site-operations dataset, becomes a clean, validated canonical dataset with a quality report and capabilities.

## Prerequisites
Phase 0 complete. No real data is involved in this project; do not request or connect to any.

## Tasks
1. Migration: `datasets`, `records`, `category_settings`, `entity_plans`, `completion_snapshots` with indexes.
2. `ingestion/`: `read_table`, `suggest_mapping`, `apply_mapping`, `check_quality`, `persist`, each separately tested with fixture files (clean, messy dates, duplicates, negative amounts, near-duplicate categories).
3. Endpoints: `/datasets/preview`, `/datasets`, list, detail, `/quality`, `/capabilities`.
4. `synthetic/` generator and typed config per `03-DATA.md`, with `ground_truth.csv` output and CSV export. Tests: determinism for a fixed seed, planted overruns and anomalies present, wage revisions present.
5. `adapters/site_operations.py` with tests (as-of wage join correctness, material amount formula, category normalisation). Endpoint `/datasets/synthetic`.
5b. Seed command: demo workspace and datasets per `03-DATA.md`, deterministic and idempotent.
6. Web: datasets list and the import wizard (file, mapping with suggestions, quality review with example rows, confirm). Dataset detail page showing capabilities and quality.
7. Category settings UI: mark each category variable or fixed.

## Acceptance criteria
- Uploading a messy CSV produces a quality report that lists each issue with count and examples; rejected rows are listed, never silently dropped.
- Re-running the seed command does not duplicate data.
- The synthetic dataset loads through the adapter and ingestion path; labour amounts match a hand-computed as-of wage fixture; the same seed yields identical data.
- Capabilities correctly report revenue, quantity, history length and entity count for three different fixtures.
- Ingestion tests cover every quality check; `make check` passes.

## Out of scope
Charts, analytics engines, scenarios, any connection to real systems.
