import json
from typing import Any
from uuid import UUID, uuid4

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.errors import DomainError
from app.ingestion import capabilities, check_quality, invalid


def find(s: Session, w: UUID, id: UUID) -> dict[str, Any]:
    row = (
        s.execute(text("select * from datasets where workspace_id=:w and id=:id"), dict(w=w, id=id))
        .mappings()
        .first()
    )
    if not row:
        raise DomainError(404, "not_found", "Dataset not found.")
    settings = s.execute(
        text("select category,behaviour from category_settings where dataset_id=:id"), dict(id=id)
    )
    revenue = s.scalars(
        text("""select distinct r.category from records r join datasets d on d.id=r.dataset_id
        where d.workspace_id=:w and d.id=:id and r.kind='revenue' order by r.category"""),
        dict(w=w, id=id),
    )
    return dict(row, categories={k: v for k, v in settings}, revenue_categories=list(revenue))


def listing(s: Session, w: UUID) -> list[dict[str, Any]]:
    return [
        dict(r)
        for r in s.execute(
            text("""select id,name,source,row_count,date_min,date_max
 from datasets where workspace_id=:w order by created_at desc"""),
            dict(w=w),
        ).mappings()
    ]


def change(s: Session, w: UUID, id: UUID, category: str, behaviour: str) -> dict[str, Any]:
    if category not in find(s, w, id)["categories"]:
        raise invalid("Unknown category.")
    s.execute(
        text("""update category_settings set behaviour=:b
 where dataset_id=:id and category=:c"""),
        dict(id=id, b=behaviour, c=category),
    )
    s.commit()
    return find(s, w, id)


def persist(  # noqa: PLR0913, PLR0917
    s: Session,
    w: UUID,
    name: str,
    source: str,
    d: pd.DataFrame,
    mapping: dict[str, str],
    plans: list[dict[str, Any]] | None = None,
    snapshots: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    valid, report = check_quality(d)
    if valid.empty or not name.strip():
        raise invalid("Provide a name and at least one valid row.")
    id = uuid4()
    result = s.execute(
        text("""insert into datasets(id,workspace_id,name,source,mapping,quality,
 capabilities,row_count,date_min,date_max) values(:id,:w,:n,:source,:m,:q,:caps,:count,:lo,:hi)
 on conflict(workspace_id,name) do nothing returning id"""),
        dict(
            id=id,
            w=w,
            n=name.strip(),
            source=source,
            m=json.dumps(mapping),
            q=json.dumps(report),
            caps=json.dumps(capabilities(valid, bool(plans and snapshots))),
            count=len(valid),
            lo=valid.occurred_on.min(),
            hi=valid.occurred_on.max(),
        ),
    )
    if not result.scalar():
        raise DomainError(409, "duplicate_name", "Choose another dataset name.")
    rows = valid.assign(dataset_id=str(id), occurred_on=valid.occurred_on.dt.strftime("%Y-%m-%d"))
    for start in range(0, len(rows), 2000):
        s.execute(
            text("""insert into records(
 dataset_id,occurred_on,entity,category,kind,amount,quantity,unit,meta)
 select * from jsonb_to_recordset(cast(:rows as jsonb)) as x(dataset_id uuid,occurred_on date,
 entity text,category text,kind text,amount numeric,quantity numeric,unit text,meta jsonb)"""),
            dict(rows=rows.iloc[start : start + 2000].to_json(orient="records")),
        )
    s.execute(
        text("""insert into category_settings select distinct dataset_id,category,'variable'
 from records where dataset_id=:id and kind='cost'"""),
        dict(id=id),
    )
    if plans and snapshots:
        s.execute(
            text(
                "insert into entity_plans values("
                ":id,:entity,:contract_value,:budgeted_cost,:start_date,:planned_end)"
            ),
            [dict(p, id=id) for p in plans],
        )
        s.execute(
            text("insert into completion_snapshots values(:id,:entity,:as_of,:percent_complete)"),
            [dict(p, id=id) for p in snapshots],
        )
    s.commit()
    return find(s, w, id)
