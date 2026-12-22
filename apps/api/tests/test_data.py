import json
from io import BytesIO

import pandas as pd
from fastapi.testclient import TestClient

from app.adapters.site_operations import adapt
from app.ingestion import apply_mapping, capabilities, read_table
from app.synthetic import Config, generate


def test_upload(client: TestClient) -> None:
    account = {"email": "files@example.com", "password": "synthetic-password"}
    client.post("/api/v1/auth/register", json=account)
    url = "/api/v1/datasets"
    files = {
        "file": (
            "test.csv",
            b"Date,Cost,Item,Qty,Site\n13/01/2024,30,Cement,2,A\n13/01/2024,30,Cement,2,A\n01/02/2024,50,Cemnt,3,B\nbad,-1,Cement,,A\n2099-01-01,,Tile,,A\n2020-01-01,0,Tile,,A",
        )
    }
    p = client.post(url + "/preview", files=files).json()
    form = {"mapping": json.dumps(p["mapping"]), "name": "Test", "dayfirst": "true"}
    q = client.post(url + "/preview", files=files, data=form).json()
    assert q["rejected"] == [5, 6, 7]
    assert all(c["count"] for c in q["checks"] if c["label"] != "Unknown kind")
    d = client.post(url, files=files, data=form).json()
    path = url + "/" + d["id"]
    assert client.get(path + "/quality").json() == q
    assert client.get(path + "/capabilities").json() == dict(
        has_revenue=False, has_quantity=True, has_plans=False, history_days=19, entity_count=2
    )
    setting = {"category": "Cement", "behaviour": "fixed"}
    assert client.post(path + "/categories", json=setting).json()["categories"]["Cement"] == "fixed"
    assert client.get(path).json()["row_count"] == 3
    client.post("/api/v1/auth/register", json={**account, "email": "second@example.com"})
    assert client.get(path).status_code == 404
    assert client.post(path + "/categories", json=setting).status_code == 404
    assert client.get(url).json() == {"items": []}
    assert client.post(url + "/synthetic").json()["capabilities"]["has_plans"]


def test_excel() -> None:
    b = BytesIO()
    pd.DataFrame({"date": ["2024-01-01"], "amount": [50]}).to_excel(b, index=False)
    d = apply_mapping(
        read_table(b.getvalue(), "a.xlsx"), {"occurred_on": "date", "amount": "amount"}
    )
    assert capabilities(d) == dict(
        has_revenue=False, has_quantity=False, has_plans=False, history_days=0, entity_count=1
    )


def test_generator() -> None:
    t = generate(Config())
    for key, frame in generate(Config()).items():
        pd.testing.assert_frame_equal(t[key], frame)
    d, plans, _ = adapt(t)
    assert capabilities(d, True)["has_revenue"]
    assert t["ground_truth"].type.nunique() == 4
    cost = d[d.kind == "cost"].groupby("entity").amount.sum()
    assert sum(cost[p["entity"]] > p["budgeted_cost"] * 1.05 for p in plans) == 2
    t["wage_history"] = pd.DataFrame(
        dict(
            worker_id=[0, 0],
            effective_from=pd.to_datetime(["2024-01-01", "2024-02-01"]),
            rate=[500, 600],
        )
    )
    t["attendance"] = pd.DataFrame(
        dict(
            worker_id=[0, 0],
            site_id=[0, 0],
            date=pd.to_datetime(["2024-01-31", "2024-02-01"]),
            work_units=[1, 0.5],
            ref=["a", "b"],
        )
    )
    t["materials"] = (
        t["materials"]
        .head(1)
        .assign(category="cement bag", quantity=3, rate=100, discount=20, additional_charges=5)
    )
    rows = adapt(t)[0]
    assert rows.amount.head(3).tolist() == [500, 300, 285]
    assert rows.category.iloc[2] == "Cement"
