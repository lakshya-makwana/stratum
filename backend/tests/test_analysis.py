import json
from datetime import date

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.analytics.cost_control import cost_control
from app.analytics.diagnosis import pareto, profit_bridge, variance_bridge
from app.analytics.overview import breakdown, kpis, time_series
from app.schemas.analysis import Period

A = Period(start=date(2025, 1, 1), end=date(2025, 1, 2))
B = Period(start=date(2025, 1, 3), end=date(2025, 1, 4))


@pytest.fixture
def ledger() -> pd.DataFrame:
    return pd.DataFrame(
        dict(
            occurred_on=pd.to_datetime(["2025-01-01"] * 4 + ["2025-01-04"] * 3),
            entity="North",
            category=["Wages", "Sand", "Fuel", "Sales", "Wages", "Cement", "Sales"],
            amount=[50, 30, 20, 150, 65.25, 9.99, 125],
            kind=["cost"] * 3 + ["revenue", "cost", "cost", "revenue"],
        )
    )


def test_80_percent_includes_crossing_row(ledger: pd.DataFrame) -> None:
    items = pareto(ledger.head(4), "category")
    assert [i.share for i in items] == [0.5, 0.3, 0.2]
    assert sum(i.share for i in items) == 1
    assert [i.vital for i in items] == [True, True, False]
    assert [i.vital for i in pareto(ledger.tail(3), "category")] == [True, False]
    assert pareto(ledger.head(0), "category") == []


def test_changes_reconcile_including_new_and_missing_groups(ledger: pd.DataFrame) -> None:
    result = variance_bridge(ledger[ledger.kind == "cost"], A, B, "category")
    assert [i.change for i in result.items] == [-30, -20, 15.25, 9.99]
    assert sum(round(i.change * 100) for i in result.items) == round(result.change * 100) == -2476
    profit = profit_bridge(ledger, A, B)
    assert profit and profit.before == 50 and profit.after == 49.76
    assert profit.items[0].change == -25
    assert sum(round(i.change * 100) for i in profit.items) == round(profit.change * 100) == -24
    assert profit_bridge(ledger.head(3), A, B) is None


def test_gaps_comparisons_and_missing_revenue(ledger: pd.DataFrame) -> None:
    assert [p.amount for p in time_series(ledger, "daily", "cost", A)] == [100, 0]
    assert time_series(ledger, "weekly", "revenue", B)[0].amount == 125
    assert breakdown(ledger.head(3), "entity")[0].amount == 100
    result = kpis(ledger, B)
    assert result.previous_period == A and result.change and result.change.profit == -0.24
    assert result.current.margin == 39.81
    assert kpis(ledger, A).previous is None
    assert kpis(ledger.head(3), A).current.profit is None
    assert kpis(ledger[ledger.kind == "revenue"], B).current.profit is None


def test_only_progress_and_receipts_through_cutoff(ledger: pd.DataFrame) -> None:
    plans = pd.DataFrame(
        dict(
            entity=["North"],
            start_date=pd.to_datetime(["2025-01-01"]),
            budgeted_cost=160,
            contract_value=250,
        )
    )
    progress = pd.DataFrame(
        dict(
            entity="North",
            as_of=pd.to_datetime(["2025-01-02", "2025-01-04"]),
            percent_complete=[50, 100],
        )
    )
    site = cost_control(ledger, plans, progress, A.end)[0]
    assert (site.actual, site.ev, site.cpi, site.eac, site.vac) == (100, 80, 0.8, 200, -40)
    assert site.receipts == 150 and site.projected_margin == 20 and site.status == "overrun"
    assert cost_control(ledger, plans, progress, A.start)[0].eac is None
    assert cost_control(ledger, plans, progress, A.end, 0.25)[0].status == "at_risk"
    assert cost_control(ledger, plans, progress.assign(percent_complete=0), A.end)[0].eac is None


def test_analysis_api_and_workspace_isolation(client: TestClient) -> None:
    account = {"email": "analysis@example.com", "password": "synthetic-password"}
    client.post("/api/v1/auth/register", json=account)
    root = "/api/v1/datasets"
    d = client.post(root + "/synthetic").json()
    path = root + "/" + d["id"]
    result = client.get(path + "/cost-control").json()
    assert not any(i["status"] == "at_risk" for i in result["sites"])
    assert [i["entity"] for i in result["sites"] if i["status"] == "overrun"] == [
        "Site 1",
        "Site 2",
    ]
    assert client.get(path + "/overview").json()["totals"]["current"]["profit"] is not None
    assert client.get(path + "/diagnosis/pareto?by=entity").json()["items"][-1]["cumulative"] == 1
    query = "?start_a=2024-02-01&end_a=2024-03-01&start=2024-04-01&end=2024-05-01"
    assert client.get(path + "/diagnosis/variance" + query).json()["profit"]
    assert client.get(path + "/overview?start=2090-01-01").status_code == 422
    client.post("/api/v1/auth/register", json={**account, "email": "private@example.com"})
    for suffix in [
        "/overview",
        "/diagnosis/variance" + query,
        "/diagnosis/pareto",
        "/cost-control",
    ]:
        assert client.get(path + suffix).status_code == 404


def test_cost_only_limits(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"email": "cost@example.com", "password": "long-test-password"},
    )
    root = "/api/v1/datasets"
    d = client.post(
        root,
        files={"file": ("a.csv", b"Date,Amount\n2024-01-02,20\n2024-01-02,30")},
        data={"name": "Costs", "mapping": json.dumps({"occurred_on": "Date", "amount": "Amount"})},
    ).json()
    path = root + "/" + d["id"]
    overview = client.get(path + "/overview").json()
    assert overview["revenues"] == [] and overview["count"] == 2
    for suffix in ["/cost-control", "/diagnosis/pareto?kind=revenue"]:
        response = client.get(path + suffix)
        assert (
            response.status_code == 422
            and response.json()["error"]["code"] == "capability_unavailable"
        )
