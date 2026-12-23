from typing import Annotated

import numpy as np
import pandas as pd
from pydantic import BaseModel, Field
from scipy.optimize import linprog  # type: ignore[import-untyped]

Amount = Annotated[float, Field(ge=0, le=1e12, allow_inf_nan=False)]


class Segment(BaseModel):
    capacity: Amount
    rate: Amount


class Channel(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    minimum: Amount
    maximum: Amount
    segments: list[Segment] = Field(min_length=1, max_length=12)


class Budget(BaseModel):
    budget: Amount
    channels: list[Channel] = Field(min_length=1, max_length=30)


class Staffing(BaseModel):
    requirements: dict[str, Amount] = Field(default_factory=dict)


class Allocation(BaseModel):
    name: str
    baseline: float
    plan: float
    rate: float | None = None


class Plan(BaseModel):
    rows: list[Allocation]
    baseline: float
    objective: float
    improvement: float
    requirements: dict[str, float] = Field(default_factory=dict)


def budget(body: Budget) -> Plan:
    channels = body.channels
    if len({c.name.strip() for c in channels}) != len(channels):
        raise ValueError("Give every channel a distinct name.")
    lower = np.array([c.minimum for c in channels])
    upper = np.array([min(c.maximum, sum(s.capacity for s in c.segments)) for c in channels])
    if (lower > upper).any() or lower.sum() > body.budget:
        raise ValueError("Minimum spend exceeds the budget, channel limit or segment capacity.")
    for c in channels:
        if any(a.rate < b.rate for a, b in zip(c.segments, c.segments[1:], strict=False)):
            raise ValueError("Order segments by decreasing return per unit.")
    segments = [s for c in channels for s in c.segments]
    rates = np.array([s.rate for s in segments])
    matrix = np.repeat(np.eye(len(channels)), [len(c.segments) for c in channels], axis=1)
    result = linprog(
        -rates,
        A_ub=np.vstack([matrix, -matrix, np.ones(len(rates))]),
        b_ub=np.r_[upper, -lower, body.budget],
        bounds=[(0, s.capacity) for s in segments],
        method="highs",
    )
    if not result.success:
        raise ValueError("No feasible plan. Check spend limits and available budget.")
    lo, hi = 0.0, body.budget
    for _ in range(80):
        mid = (lo + hi) / 2
        if np.clip(mid, lower, upper).sum() > body.budget:
            hi = mid
        else:
            lo = mid
    split = np.clip(lo, lower, upper)
    rows = []
    base = 0.0
    for c, value, optimal in zip(channels, split, matrix @ result.x, strict=True):
        rows.append(Allocation(name=c.name, baseline=value, plan=optimal))
        remaining = value
        for s in c.segments:
            spend = min(remaining, s.capacity)
            base += spend * s.rate
            remaining -= spend
    return Plan(
        rows=rows, baseline=base, objective=-result.fun, improvement=max(0, -result.fun - base)
    )


MIN_SITES = 2


def workforce(df: pd.DataFrame, body: Staffing) -> Plan:
    if df.empty or df.entity.nunique() < MIN_SITES:
        raise ValueError(
            "Workforce planning needs daily wages, worker skills and at least two sites."
        )
    rows = []
    needs: dict[str, float] = {}
    base = objective = 0.0
    for skill, group in df.groupby("skill", sort=True):
        history = group.pivot_table(
            index="worker", columns="entity", values="quantity", aggfunc="sum", fill_value=0
        )
        history = history / df.occurred_on.nunique()
        totals = group.groupby("worker")[["amount", "quantity"]].sum()
        rates = (totals.amount / totals.quantity).to_numpy(dtype=float)
        labels = [f"{site} · {skill}" for site in history.columns]
        demand = np.array(
            [
                body.requirements.get(key, float(history[site].sum()))
                for key, site in zip(labels, history.columns, strict=True)
            ]
        )
        needs.update(zip(labels, demand.tolist(), strict=True))
        # Preserve historical site shares under overrides, with one day available per worker.
        baseline = history.to_numpy() / history.sum().to_numpy() * demand
        n, m = history.shape
        capacity = np.maximum(1, history.sum(axis=1).to_numpy())
        if demand.sum() > capacity.sum() + 1e-8:
            raise ValueError(f"Demand exceeds available capacity for {skill}. Reduce headcount.")
        # Redistribute overflow to available peers in proportion to spare capacity.
        used = baseline.sum(axis=1)
        if (used > capacity + 1e-8).any():
            baseline *= (capacity / np.maximum(capacity, used))[:, None]
            spare = capacity - baseline.sum(axis=1)
            baseline += np.outer(spare / spare.sum(), demand - baseline.sum(axis=0))
        result = linprog(
            np.repeat(rates, m),
            A_ub=np.repeat(np.eye(n), m, axis=1),
            b_ub=capacity,
            A_eq=np.tile(np.eye(m), n),
            b_eq=demand,
            method="highs",
        )
        if not result.success:
            raise ValueError(f"Insufficient capacity for {skill}.")
        plan = result.x.reshape(n, m)
        base += float(rates @ baseline.sum(axis=1))
        objective += result.fun
        for i, j in np.ndindex(n, m):
            if baseline[i, j] or plan[i, j]:
                rows.append(
                    Allocation(
                        name=f"{labels[j]} · crew {i + 1}",
                        rate=float(rates[i]),
                        baseline=baseline[i, j],
                        plan=plan[i, j],
                    )
                )
    if body.requirements.keys() - needs.keys():
        raise ValueError("Choose a listed site and skill.")
    return Plan(
        rows=rows,
        baseline=base,
        objective=objective,
        improvement=max(0, base - objective),
        requirements=needs,
    )
