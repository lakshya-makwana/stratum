from uuid import UUID, uuid4

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.errors import DomainError
from app.schemas.analysis import Period
from app.schemas.scenarios import SavedList, SavedScenario, ScenarioSnapshot


def amounts(s: Session, workspace: UUID, dataset: UUID, period: Period) -> pd.DataFrame:
    result = s.execute(
        text("""
        SELECT r.kind, r.category, sum(r.amount)::float8 AS amount
        FROM records r JOIN datasets d ON d.id=r.dataset_id
        WHERE d.workspace_id=:w AND d.id=:id AND r.occurred_on BETWEEN :start AND :end
        GROUP BY r.kind,r.category ORDER BY r.kind,r.category
    """),
        dict(w=workspace, id=dataset, start=period.start, end=period.end),
    )
    return pd.DataFrame(result.all(), columns=list(result.keys()))


def insert(s: Session, workspace: UUID, dataset: UUID, entry: ScenarioSnapshot) -> SavedScenario:
    scenario = uuid4()
    row = s.execute(
        text("""
        INSERT INTO scenarios(id,dataset_id,name,assumptions,result)
        SELECT :scenario,d.id,:name,cast(:inputs as jsonb),cast(:result as jsonb)
        FROM datasets d WHERE d.workspace_id=:w AND d.id=:id
        ON CONFLICT (dataset_id,name) DO NOTHING RETURNING created_at
    """),
        dict(
            scenario=scenario,
            w=workspace,
            id=dataset,
            name=entry.name,
            inputs=entry.assumptions.model_dump_json(),
            result=entry.result.model_dump_json(),
        ),
    )
    created = row.scalar_one_or_none()
    if created is None:
        raise DomainError(409, "duplicate_name", "Choose a different scenario name.")
    s.commit()
    return SavedScenario(**entry.model_dump(), id=scenario, created_at=created)


def listing(s: Session, workspace: UUID, dataset: UUID, limit: int, offset: int) -> SavedList:
    params = dict(w=workspace, id=dataset, limit=limit, offset=offset)
    total = s.scalar(
        text("""
        SELECT count(sc.id) FROM datasets d LEFT JOIN scenarios sc ON sc.dataset_id=d.id
        WHERE d.workspace_id=:w AND d.id=:id GROUP BY d.id
    """),
        params,
    )
    if total is None:
        raise DomainError(404, "not_found", "Dataset not found.")
    rows = s.execute(
        text("""
        SELECT sc.* FROM scenarios sc JOIN datasets d ON d.id=sc.dataset_id
        WHERE d.workspace_id=:w AND d.id=:id
        ORDER BY sc.created_at DESC,sc.id LIMIT :limit OFFSET :offset
    """),
        params,
    ).mappings()
    return SavedList(items=[SavedScenario.model_validate(row) for row in rows], total=total)


def delete(s: Session, workspace: UUID, dataset: UUID, scenario: UUID) -> None:
    found = s.scalar(
        text("""
        DELETE FROM scenarios sc USING datasets d
        WHERE sc.dataset_id=d.id AND d.workspace_id=:w AND d.id=:id AND sc.id=:scenario
        RETURNING sc.id
    """),
        dict(w=workspace, id=dataset, scenario=scenario),
    )
    if found is None:
        raise DomainError(404, "not_found", "Scenario not found.")
    s.commit()
