import numpy as np
import pandas as pd
from pydantic import BaseModel, Field


class Simulation(BaseModel):
    horizon_days: int = Field(default=30, ge=1, le=365)
    simulations: int = Field(default=10000, ge=1, le=20000)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)
    budget: float | None = Field(default=None, ge=0, allow_inf_nan=False)


class Risk(BaseModel):
    days: int
    warning: str | None
    mean: float
    p5: float
    p50: float
    p95: float
    exceedance: float | None
    loss: float | None
    edges: list[float]
    counts: list[int]


TAIL_MINIMUM = 90


def monte_carlo(
    df: pd.DataFrame,
    horizon_days: int,
    simulations: int = 10000,
    seed: int = 42,
    budget: float | None = None,
) -> Risk:
    daily = df.pivot_table(
        index="occurred_on",
        columns=["kind", "category"],
        values="amount",
        aggfunc="sum",
        fill_value=0,
    )
    if "cost" not in daily:
        raise ValueError("Add cost records to estimate spending risk.")
    # Summing categories before indexing preserves each sampled day's joint outcome.
    rng = np.random.default_rng(seed)
    costs = daily.xs("cost", axis=1, level=0).to_numpy(dtype=float).sum(axis=1)
    revenue = (
        daily.xs("revenue", axis=1, level=0).to_numpy(dtype=float).sum(axis=1)
        if "revenue" in daily
        else None
    )
    totals = np.empty(simulations)
    losses = 0
    batch = 512
    for i in range(0, simulations, batch):
        part = totals[i : i + batch]
        draws = rng.integers(len(daily), size=(len(part), horizon_days))
        part[:] = costs[draws].sum(axis=1)
        if revenue is not None:
            losses += int((revenue[draws].sum(axis=1) < part).sum())
    counts, edges = np.histogram(totals, bins=24 if np.ptp(totals) else 1)
    low, mid, high = np.percentile(totals, [5, 50, 95])
    return Risk(
        days=len(daily),
        warning="Under 90 observed days. Tail estimates are unreliable."
        if len(daily) < TAIL_MINIMUM
        else None,
        mean=float(totals.mean()),
        p5=low,
        p50=mid,
        p95=high,
        exceedance=float((totals > budget).mean()) if budget is not None else None,
        loss=losses / simulations if revenue is not None else None,
        edges=edges.tolist(),
        counts=counts.tolist(),
    )
