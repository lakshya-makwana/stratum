# Backend standards

## Principles
Routers are thin, services orchestrate, repositories hold SQL, analytics is pure. Code is typed, small and boring. If an experienced reviewer would ask "why is this here?", remove it.

## Structure and style
- Python 3.12, `from __future__ import annotations` not required. Full type hints, `mypy --strict` clean.
- `ruff` for lint and format with rules `E,F,I,UP,B,SIM,PL`. Line length 100.
- Functions under about 30 lines, one responsibility, early returns instead of nesting. Prefer pure functions and dataclasses or Pydantic models over classes with state.
- Vectorised pandas and numpy. No Python loops over rows. No `iterrows`, no `apply` where a vector operation exists.
- Constants live next to their use or in the module that owns them. No global mutable state.
- Domain errors are small exception classes in `core/errors.py` (`NotFound`, `CapabilityUnavailable`, `ValidationFailed`), converted to the error envelope by one handler.
- Settings only through a cached `get_settings()` using `pydantic-settings`.
- Logging with the standard `logging` module, structured fields, no `print`.

## Reference shapes
Router:
```python
@router.get("/{dataset_id}/diagnosis/pareto", response_model=ParetoResult)
def get_pareto(
    dataset_id: UUID,
    by: Dimension = Dimension.category,
    ctx: Context = Depends(workspace_context),
) -> ParetoResult:
    return diagnosis_service.pareto(ctx, dataset_id, by)
```
Service:
```python
def pareto(ctx: Context, dataset_id: UUID, by: Dimension) -> ParetoResult:
    df = records_repository.load_frame(ctx.session, ctx.workspace_id, dataset_id, kind="cost")
    return diagnosis.pareto(df, by.value)
```
Analytics:
```python
def pareto(df: pd.DataFrame, by: str) -> ParetoResult:
    totals = df.groupby(by)["amount"].sum().sort_values(ascending=False)
    share = totals / totals.sum()
    cumulative = share.cumsum()
    items = [ParetoItem(name=n, amount=a, share=s, cumulative=c)
             for n, a, s, c in zip(totals.index, totals, share, cumulative)]
    return ParetoResult(items=items, vital_few=int((cumulative < 0.8).sum()) + 1)
```

## Persistence
- SQLAlchemy 2.0 declarative models with typed `Mapped[...]`. Alembic migration per schema change; never edit applied migrations.
- Every repository function takes `workspace_id` and applies it. A missing or foreign record raises `NotFound` (404), never leaks existence.
- Bulk ingestion in chunks of a few thousand rows inside one transaction.
- Analytical results that are expensive and deterministic may be cached in-process keyed by (dataset_id, params, dataset version). Invalidate on re-import. Do not add Redis.

## Security
- Passwords hashed with a modern algorithm (argon2 or bcrypt). JWT in an httpOnly, secure, same-site cookie. Short expiry with refresh.
- Upload limits on size and type, parsed in memory, never executed. Reject formulas in Excel cells by reading values only.
- CORS restricted to the web origin. Rate limit auth and upload endpoints.
- Demo endpoints are read-only and scoped to the demo dataset.

## Testing
- `pytest`, with `pytest-cov`. Analytics: unit tests with exact expectations. Services and routers: integration tests against a real Postgres (container in CI), using a transaction-rollback fixture. No mocks of the database.
- Test names describe behaviour (`test_variance_bridge_contributions_sum_to_total_change`).
- Coverage target: analytics 95 percent, overall 80 percent. Coverage is a floor, not a goal.

## API conventions
- Plural resource paths, snake_case JSON, ISO 8601 dates, money as numbers with two decimals and the currency stated once per response.
- Pagination (`limit`, `offset`) on list endpoints that can exceed 100 rows.
- OpenAPI is the contract; the web client types are generated from it.
