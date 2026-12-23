from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from app.analytics.risk import Simulation, monte_carlo
from app.api.v1.deps import WorkspaceContext
from app.core.errors import DomainError
from app.repositories import analysis as records
from app.repositories import datasets, scenarios
from app.schemas.data import Detail
from app.services import analysis, predictions

type Section = Literal["Quality", "Diagnosis", "Forecast", "Anomalies", "Scenarios", "Risk"]
type Row = list[str | float | None]


class Report(BaseModel):
    title: str
    subtitle: str
    sections: dict[str, list[Row]]


def compile_report(ctx: WorkspaceContext, id: UUID, sections: list[Section]) -> Report:
    raw = datasets.find(ctx.session, ctx.workspace.id, id)
    d = Detail.model_validate(raw)
    currency = raw["mapping"]["currency"] if d.source == "public" else "INR"
    content: dict[str, list[Row]] = {}
    for key in dict.fromkeys(sections):
        try:
            content[key] = section(ctx, d, key)
        except DomainError as exc:
            if exc.code != "capability_unavailable":
                raise
            content[key] = [[exc.message]]
    content["Limitations"] = [
        ["Synthetic patterns are planted. Public sales and synthetic operations are separate."],
        ["Concentration and anomaly flags do not establish causes or savings."],
        ["Forecast errors describe backtests. Future results can differ."],
        ["Scenario inputs are assumptions. Price and volume vary independently."],
        ["Risk resamples observed days independently and cannot predict unseen shocks."],
    ]
    return Report(
        title=d.name,
        subtitle=f"{d.source.title()} | {d.date_min} to {d.date_max} | {currency}",
        sections=content,
    )


def cells(*values: str | float | None) -> Row:
    return list(values)


def section(ctx: WorkspaceContext, d: Detail, key: Section) -> list[Row]:
    if key == "Quality":
        return [
            ["Accepted", d.quality.accepted],
            ["Check", "Status", "Count"],
            *[cells(c.label, c.severity, c.count) for c in d.quality.checks],
        ]
    if key == "Diagnosis":
        ranked = analysis.ranked(ctx, d.id, analysis.Selection())
        return [cells(f.label, f.limitation) for f in ranked.findings] + [
            cells(i.label, i.amount) for i in ranked.items[:5]
        ]
    if key == "Scenarios":
        return scenario_rows(ctx, d.id)
    if key == "Forecast":
        df, currency = records.records(ctx.session, ctx.workspace.id, d.id)
        q = predictions.ForecastQuery(target="cost" if d.categories else "revenue")
        forecast = predictions.project(df, currency, q)
        return [
            [q.target, forecast.chosen, forecast.verdict],
            ["Model", "MAE", "MASE"],
            *[cells(m.model, m.mae, m.mase) for m in forecast.models],
            ["Day", "Estimate", "Lower", "Upper"],
            *[cells(str(p.day), p.amount, p.lower, p.upper) for p in forecast.forecast],
        ]
    if key == "Anomalies":
        df, currency = records.transactions(ctx.session, ctx.workspace.id, d.id)
        flags = predictions.review(df, currency, predictions.AnomalyQuery(limit=5))
        return [
            ["Flagged", flags.total, "Eligible", flags.eligible],
            *[cells(f.ref, f.reason) for f in flags.flags],
        ]
    return risk_rows(ctx, d)


def risk_rows(ctx: WorkspaceContext, d: Detail) -> list[Row]:
    if not d.categories:
        return [["Add cost records to estimate spending risk."]]
    df, _ = records.records(ctx.session, ctx.workspace.id, d.id)
    inputs = Simulation()
    risk = monte_carlo(df, **inputs.model_dump())
    return [
        ["Days simulated", inputs.horizon_days, "Seed", inputs.seed],
        ["Draws", inputs.simulations, "Observed days", risk.days],
        ["Mean", "P5", "Median", "P95"],
        [risk.mean, risk.p5, risk.p50, risk.p95],
        ["Loss probability", risk.loss, risk.warning],
    ]


def scenario_rows(ctx: WorkspaceContext, id: UUID) -> list[Row]:
    saved = scenarios.listing(ctx.session, ctx.workspace.id, id, 100, 0)
    if not saved.items:
        return [["No saved scenarios."]]
    rows: list[Row] = [["Name", "Revenue", "Cost", "Profit", "Inputs"]]
    for item in saved.items:
        s = item.result.scenario
        rows.append(
            [
                item.name,
                s.revenue,
                s.total_cost,
                s.profit,
                item.assumptions.model_dump_json(exclude_none=True),
            ]
        )
    if saved.total > len(saved.items):
        rows.append(["Showing latest saved scenarios", len(saved.items), "Total", saved.total])
    return rows
