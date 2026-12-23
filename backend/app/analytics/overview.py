from datetime import timedelta

import pandas as pd

from app.schemas.analysis import Dimension, Frequency, Item, Kind, Metrics, Period, Point, Totals


def within(df: pd.DataFrame, period: Period) -> pd.DataFrame:
    return df[df.occurred_on.between(pd.Timestamp(period.start), pd.Timestamp(period.end))]


def metrics(df: pd.DataFrame, period: Period) -> Metrics:
    rows = within(df, period)
    totals = rows.groupby("kind").amount.sum()
    cost = round(float(totals.get("cost", 0)), 2) if df.kind.eq("cost").any() else None
    revenue = round(float(totals.get("revenue", 0)), 2) if df.kind.eq("revenue").any() else None
    profit = round(revenue - cost, 2) if revenue is not None and cost is not None else None
    margin = round(100 * profit / revenue, 2) if revenue and profit is not None else None
    return Metrics(cost=cost, revenue=revenue, profit=profit, margin=margin)


def difference(a: float | None, b: float | None) -> float | None:
    return round(b - a, 2) if a is not None and b is not None else None


def kpis(df: pd.DataFrame, period: Period) -> Totals:
    current = metrics(df, period)
    start = period.start - (period.end - period.start) - timedelta(days=1)
    if start < df.occurred_on.min().date():
        return Totals(current=current, previous=None, change=None, previous_period=None)
    previous = Period(start=start, end=period.start - timedelta(days=1))
    old = metrics(df, previous)
    delta = Metrics(
        cost=difference(old.cost, current.cost),
        revenue=difference(old.revenue, current.revenue),
        profit=difference(old.profit, current.profit),
        margin=difference(old.margin, current.margin),
    )
    return Totals(current=current, previous=old, change=delta, previous_period=previous)


def time_series(df: pd.DataFrame, freq: Frequency, kind: Kind, period: Period) -> list[Point]:
    if not df.kind.eq(kind).any():
        return []
    rule = {"daily": "D", "weekly": "W-SUN", "monthly": "M"}[freq]
    rows = within(df[df.kind == kind], period)
    buckets = rows.occurred_on.dt.to_period(rule)
    amounts = rows.groupby(buckets).amount.sum()
    index = pd.period_range(period.start, period.end, freq=rule)
    return [
        Point(day=max(period.start, b.start_time.date()), amount=round(float(x), 2))
        for b, x in zip(index, amounts.reindex(index, fill_value=0), strict=True)
    ]


def breakdown(df: pd.DataFrame, by: Dimension) -> list[Item]:
    amounts = df.groupby(by).amount.sum().sort_values(ascending=False, kind="stable")
    return [Item(label=str(k), amount=round(float(v), 2)) for k, v in amounts.items()]
