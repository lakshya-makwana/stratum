from hashlib import sha256
from typing import Any

import pandas as pd

from app.ingestion import ALIASES, apply_mapping


def adapt(
    t: dict[str, pd.DataFrame],
) -> tuple[pd.DataFrame, list[dict[str, Any]], list[dict[str, Any]]]:
    sites = t["sites"].set_index("site_id").site_name
    a = pd.merge_asof(
        t["attendance"].sort_values("date"),
        t["wage_history"].sort_values("effective_from"),
        by="worker_id",
        left_on="date",
        right_on="effective_from",
    )
    hashes = {i: sha256(str(i).encode()).hexdigest() for i in t["workers"].worker_id}
    a = a.assign(
        occurred_on=a.date,
        amount=a.work_units * a.rate,
        quantity=a.work_units,
        unit="day",
        category="Labour",
        kind="cost",
        skill=a.worker_id.map(t["workers"].set_index("worker_id").skill),
        worker=a.worker_id.map(hashes),
    )
    m = t["materials"]
    m = m.assign(
        occurred_on=m.purchase_date,
        amount=m.quantity * m.rate - m.discount + m.additional_charges,
        category=m.category.replace({"cement bag": "Cement", "tiles": "Tile"}),
        unit=m.unit.str.lower(),
        kind="cost",
    )
    r = t["receipts"]
    r = r.assign(occurred_on=r.date, category="Client payment", kind="revenue", unit="")
    raw = pd.concat([a, m, r], ignore_index=True)
    raw["entity"] = raw.site_id.map(sites)
    d = apply_mapping(raw, {k: k for k in ALIASES})
    d["meta"] = pd.Series(
        raw[["ref", "worker", "skill", "invoice_ref", "vendor"]].to_dict("records")
    )

    def linked(name: str) -> list[dict[str, Any]]:
        frame = t[name].copy()
        frame["entity"] = frame.pop("site_id").map(sites)
        return [{str(k): v for k, v in row.items()} for row in frame.to_dict("records")]

    return d, linked("contracts"), linked("progress")
