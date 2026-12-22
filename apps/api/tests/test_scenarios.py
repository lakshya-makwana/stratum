import json
from datetime import date

import pandas as pd
from fastapi.testclient import TestClient

from app.analytics.scenarios import Baseline, baseline, compare, sensitivity, simulate
from app.schemas.analysis import Period
from app.schemas.scenarios import Assumptions

PERIOD = Period(start=date(2025, 1, 1), end=date(2025, 1, 10))
REFERENCE = Baseline(240, {"Materials": 153}, {"Rent": 68.4}, True)
CHANGES = Assumptions(
    horizon_days=10,
    price_change_pct=5,
    volume_change_pct=-2,
    category_cost_change_pct={"Materials": -4},
)


def test_reference_case_and_side_by_side_changes() -> None:
    result = simulate(REFERENCE, CHANGES, PERIOD, "INR")
    assert result.scenario.revenue == 246.96
    assert result.scenario.variable_cost == 143.94
    assert result.scenario.profit == 34.62
    assert result.scenario.margin == 14.02
    assert result.delta.profit == 16.02
    changes = compare([result.scenario, result.baseline], result.baseline)
    assert changes[0] == result.delta and changes[1].profit == 0


def test_sensitivity_uses_modeled_levels_and_orders_by_impact() -> None:
    base = Baseline(200, {"Wages": 80, "Fuel": 20}, {"Rent": 40}, True)
    inputs = Assumptions(
        price_change_pct=10,
        volume_change_pct=50,
        category_cost_change_pct={"Wages": 25},
        fixed_cost_delta=10,
    )
    impacts = sensitivity(base, inputs)
    assert [(i.label, i.down, i.up) for i in impacts] == [
        ("Price", -33, 33),
        ("Volume", -15, 15),
        ("Wages cost", 15, -15),
        ("Fixed cost total", 5, -5),
        ("Rent cost", 4, -4),
        ("Fuel cost", 3, -3),
    ]
    assert sensitivity(base, Assumptions())[0].up == 20


def test_cost_only_revenue_only_and_scaling() -> None:
    df = pd.DataFrame(dict(kind=["cost", "cost"], category=["A", "B"], amount=[10, 20]))
    costs = baseline(df, PERIOD, 30, {"B": "fixed"}, False)
    result = simulate(
        costs,
        Assumptions(horizon_days=30, category_cost_change_pct={"B": 10}, fixed_cost_delta=-5),
        PERIOD,
        "INR",
    )
    assert result.scenario.total_cost == 91 and result.delta.total_cost == 1
    assert result.measure == "total_cost" and result.scenario.profit is None
    assert result.sensitivity[0].up == 6.6
    sales = baseline(df.assign(kind="revenue"), PERIOD, 10, {}, True)
    revenue = simulate(sales, Assumptions(volume_change_pct=-100, horizon_days=10), PERIOD, "GBP")
    assert revenue.scenario.revenue == 0 and revenue.scenario.margin is None
    assert revenue.scenario.total_cost is None and revenue.measure == "revenue"


def upload(client: TestClient, name: str, rows: str) -> str:
    mapping = dict(occurred_on="Date", kind="Kind", amount="Amount", category="Category")
    data = client.post(
        "/api/v1/datasets",
        files={"file": ("demo.csv", ("Date,Kind,Amount,Category\n" + rows).encode())},
        data={"name": name, "mapping": json.dumps(mapping)},
    ).json()
    return "/api/v1/datasets/" + str(data["id"])


def register(client: TestClient, name: str) -> None:
    client.post(
        "/api/v1/auth/register",
        json=dict(email=name + "@example.com", password="synthetic-password"),
    )


def test_save_reload_three_compare_delete_and_isolation(client: TestClient) -> None:
    register(client, "lab")
    dataset = upload(
        client,
        "Plan",
        "2025-01-01,revenue,240,Sales\n2025-01-01,cost,153,Materials\n2025-01-10,cost,68.4,Rent",
    )
    client.post(dataset + "/categories", json=dict(category="Rent", behaviour="fixed"))
    path = dataset + "/scenarios"
    body = CHANGES.model_dump(mode="json")
    preview = client.post(path + "/simulate", json=body).json()
    assert preview["scenario"]["profit"] == 34.62
    assert client.get(path).json()["items"] == []
    for name, price in [("A", 5), ("B", 6), ("C", 7)]:
        response = client.post(path, json={**body, "name": name, "price_change_pct": price})
        assert response.status_code == 201
    assert client.post(path, json={**body, "name": " A "}).status_code == 409
    client.post(dataset + "/categories", json=dict(category="Rent", behaviour="variable"))
    saved = client.get(path).json()
    assert saved["total"] == 3
    by_name = {s["name"]: s for s in saved["items"]}
    assert by_name["A"]["result"] == preview
    assert by_name["C"]["result"]["delta"]["profit"] == 20.72
    assert len(client.get(path + "?limit=1&offset=1").json()["items"]) == 1
    delete = path + "/" + by_name["B"]["id"]
    assert client.delete(delete, headers={"Origin": "https://wrong.example"}).status_code == 403
    assert client.delete(delete).status_code == 204
    assert {s["name"] for s in client.get(path).json()["items"]} == {"A", "C"}
    assert client.delete(delete).status_code == 404
    register(client, "other")
    assert client.get(path).status_code == 404
    assert client.post(path + "/simulate", json={}).status_code == 404
    assert client.post(path, json={"name": "foreign"}).status_code == 404
    assert client.delete(path + "/" + by_name["A"]["id"]).status_code == 404


def test_limits_and_cost_only_requests(client: TestClient) -> None:
    register(client, "limitslab")
    path = (
        upload(client, "Costs", "2025-01-01,cost,10,Fuel\n2025-01-10,cost,20,Fuel") + "/scenarios"
    )
    result = client.post(path + "/simulate", json={}).json()
    assert result["baseline"]["total_cost"] == 1095 and result["scenario"]["profit"] is None
    for body in [
        dict(start="2025-01-02", end="2025-01-08"),
        dict(end="2024-12-01"),
        dict(price_change_pct=10),
        dict(category_cost_change_pct={"Other": 1}),
        dict(fixed_cost_delta=-1),
        dict(horizon_days=0),
        dict(volume_change_pct=-101),
    ]:
        assert client.post(path + "/simulate", json=body).status_code == 422
    assert client.post(path, json={"name": " "}).status_code == 422
    sales = upload(client, "Sales", "2025-01-01,revenue,240,Sales")
    assert (
        client.post(sales + "/scenarios/simulate", json={"fixed_cost_delta": 5}).status_code == 422
    )
