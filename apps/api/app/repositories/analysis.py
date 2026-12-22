from uuid import UUID

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.errors import DomainError


def records(session: Session, workspace: UUID, dataset: UUID) -> tuple[pd.DataFrame, str]:
    result = session.execute(
        text("""
 select r.occurred_on,r.kind,r.entity,r.category,sum(r.amount)::float8 as amount,
 count(*) as record_count,
 case when d.source='public' then d.mapping->>'currency' else 'INR' end as currency
 from datasets d join records r on r.dataset_id=d.id
 where d.workspace_id=:workspace and d.id=:dataset
 group by d.id,r.occurred_on,r.kind,r.entity,r.category
 order by r.occurred_on,r.entity,r.category,r.kind
 """),
        dict(workspace=workspace, dataset=dataset),
    )
    df = pd.DataFrame(result.all(), columns=list(result.keys()))
    if df.empty:
        raise DomainError(404, "not_found", "Dataset not found.")
    df["occurred_on"] = pd.to_datetime(df.occurred_on)
    return df, str(df.currency.iloc[0])


def plans(session: Session, workspace: UUID, dataset: UUID) -> tuple[pd.DataFrame, pd.DataFrame]:
    params = dict(workspace=workspace, dataset=dataset)
    plan = session.execute(
        text("""
 select entity,budgeted_cost::float8,contract_value::float8,start_date
 from entity_plans p join datasets d on p.dataset_id=d.id
 where d.workspace_id=:workspace and d.id=:dataset order by entity
 """),
        params,
    )
    progress = session.execute(
        text("""
 select entity,as_of,percent_complete::float8
 from completion_snapshots p join datasets d on p.dataset_id=d.id
 where d.workspace_id=:workspace and d.id=:dataset
 """),
        params,
    )
    budgets = pd.DataFrame(plan.all(), columns=list(plan.keys()))
    snapshots = pd.DataFrame(progress.all(), columns=list(progress.keys()))
    budgets["start_date"] = pd.to_datetime(budgets.start_date)
    snapshots["as_of"] = pd.to_datetime(snapshots.as_of)
    return budgets, snapshots


def transactions(session: Session, workspace: UUID, dataset: UUID) -> tuple[pd.DataFrame, str]:
    result = session.execute(
        text("""
        select coalesce(r.meta->>'ref',r.id::text) as ref, r.occurred_on,r.entity,
        r.category,r.kind,r.amount::float8,r.quantity::float8,r.unit,
        case when d.source='public' then d.mapping->>'currency' else 'INR' end as currency
        from datasets d join records r on r.dataset_id=d.id
        where d.workspace_id=:workspace and d.id=:dataset order by r.id
    """),
        dict(workspace=workspace, dataset=dataset),
    )
    df = pd.DataFrame(result.all(), columns=list(result.keys()))
    if df.empty:
        raise DomainError(404, "not_found", "Dataset not found.")
    df["occurred_on"] = pd.to_datetime(df.occurred_on)
    df["quantity"] = pd.to_numeric(df.quantity)
    return df, str(df.currency.iloc[0])
