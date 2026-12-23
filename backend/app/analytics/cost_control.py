from datetime import date

import pandas as pd

from app.schemas.analysis import Site


def cost_control(
    df: pd.DataFrame,
    plans: pd.DataFrame,
    snapshots: pd.DataFrame,
    as_of: date,
    tolerance: float = 0.05,
) -> list[Site]:
    cutoff = pd.Timestamp(as_of)
    latest = (
        snapshots[snapshots.as_of <= cutoff]
        .sort_values("as_of")
        .drop_duplicates("entity", keep="last")
    )
    active = plans[plans.start_date <= cutoff].merge(latest, on="entity", how="left")
    amounts = (
        df[df.occurred_on <= cutoff].groupby(["entity", "kind"]).amount.sum().unstack(fill_value=0)
    )
    data = active.join(amounts, on="entity")
    for kind in ("cost", "revenue"):
        if kind not in data:
            data[kind] = 0.0
        data[kind] = data[kind].fillna(0).round(2)
    budget = data.budgeted_cost
    data["ev"] = budget * data.percent_complete / 100
    data["cpi"] = data.ev / data.cost.where(data.cost > 0)
    data["eac"] = budget / data.cpi.where(data.cpi > 0)
    data["vac"] = budget - data.eac
    data["status"] = "on_budget"
    data.loc[data.eac.round(2) > budget, "status"] = "at_risk"
    data.loc[data.eac.round(2) > (budget * (1 + tolerance)).round(2), "status"] = "overrun"
    data.loc[data.eac.isna(), "status"] = "unavailable"
    data["margin"] = 100 * (1 - data.eac / data.contract_value.where(data.contract_value > 0))
    return site_results(data, bool(df.kind.eq("revenue").any()))


def site_results(data: pd.DataFrame, has_revenue: bool) -> list[Site]:
    result = data.rename(
        columns={
            "budgeted_cost": "budget",
            "cost": "actual",
            "as_of": "snapshot",
            "contract_value": "contract",
            "revenue": "receipts",
            "margin": "projected_margin",
        }
    )
    result = result.round({"cpi": 6, "ev": 2, "eac": 2, "vac": 2, "projected_margin": 2})
    if not has_revenue:
        result[["contract", "receipts", "projected_margin"]] = None
    values = result.astype(object).where(result.notna(), None)
    return [Site.model_validate(row) for row in values.to_dict("records")]
