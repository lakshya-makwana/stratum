import pandas as pd

from app.analytics.overview import breakdown, within
from app.schemas.analysis import Bridge, Contribution, Dimension, Finding, Kind, Period, Ranked


def pareto(df: pd.DataFrame, by: Dimension, kind: Kind = "cost") -> list[Ranked]:
    items = breakdown(df[df.kind == kind], by)
    total = sum(round(i.amount * 100) for i in items)
    running = 0
    result = []
    for item in items:
        cents = round(item.amount * 100)
        vital = running * 5 < total * 4
        running += cents
        result.append(
            Ranked(
                label=item.label,
                amount=item.amount,
                share=cents / total,
                cumulative=running / total,
                vital=vital,
            )
        )
    return result


def concentration(items: list[Ranked]) -> list[Finding]:
    if not items:
        return []
    top = [i for i in items if i.vital]
    return [
        Finding(
            label=f"{len(top)} of {len(items)} groups cover {top[-1].cumulative:.1%} of the total.",
            evidence={"amount": round(sum(i.amount for i in top), 2), "share": top[-1].cumulative},
            method="Rank groups by amount and stop at the first cumulative share of at least 80%.",
            limitation="Concentration alone does not establish waste or savings potential.",
        )
    ]


def bridge(items: list[Contribution]) -> Bridge:
    # Sum minor units so opposing movements reconcile to the last paisa.
    before = sum(round(i.before * 100) for i in items)
    after = sum(round(i.after * 100) for i in items)
    return Bridge(
        before=before / 100, after=after / 100, change=(after - before) / 100, items=items
    )


def variance_bridge(df: pd.DataFrame, period_a: Period, period_b: Period, by: Dimension) -> Bridge:
    a = within(df, period_a).groupby(by).amount.sum()
    b = within(df, period_b).groupby(by).amount.sum()
    values = pd.concat([a, b], axis=1).fillna(0).round(2)
    items = [
        Contribution(label=str(k), before=x, after=y, change=round(y - x, 2))
        for k, x, y in values.itertuples(name=None)
    ]
    return bridge(sorted(items, key=lambda i: abs(i.change), reverse=True))


def profit_bridge(df: pd.DataFrame, period_a: Period, period_b: Period) -> Bridge | None:
    if not {"cost", "revenue"} <= set(df.kind):
        return None
    sales = variance_bridge(df[df.kind == "revenue"], period_a, period_b, "category")
    costs = variance_bridge(df[df.kind == "cost"], period_a, period_b, "category")
    revenue = Contribution(
        label="Revenue", before=sales.before, after=sales.after, change=sales.change
    )
    return bridge(
        [
            revenue,
            *[
                Contribution(
                    label="Cost · " + i.label, before=-i.before, after=-i.after, change=-i.change
                )
                for i in costs.items
            ],
        ]
    )


def movement_finding(result: Bridge, kind: Kind) -> list[Finding]:
    if not result.items:
        return []
    lead = result.items[0]
    if not lead.change:
        return []
    return [
        Finding(
            label=f"{lead.label} had the largest absolute {kind} change.",
            evidence={"before": lead.before, "after": lead.after, "change": lead.change},
            method="Subtract A from B by group, treating missing groups as zero.",
            limitation="Unequal durations affect totals. Changes do not show causes.",
        )
    ]
