import argparse
import json
from hashlib import sha256
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.adapters.site_operations import adapt
from app.core.db import get_engine
from app.ingestion import apply_mapping
from app.models import User, Workspace
from app.repositories.datasets import listing, persist
from app.synthetic import Config, generate
from scripts.fetch_public_data import retail


def seed(s: Session, source: str) -> None:
    id = uuid5(NAMESPACE_URL, "stratum/demo/" + source)
    if s.get(Workspace, id) is None:
        s.add(User(id=id, email=source + "@demo.invalid", password_hash="!"))
        s.flush()
        s.add(Workspace(id=id, owner_id=id, name=source.title() + " demo"))
        s.flush()
    if existing := listing(s, id):
        if source == "synthetic":
            workers = generate(Config())["workers"]
            skills = {
                sha256(str(i).encode()).hexdigest(): skill
                for i, skill in zip(workers.worker_id, workers.skill, strict=True)
            }
            s.execute(
                text("""
                update records set meta=meta || jsonb_build_object('skill',skills.value)
                from jsonb_each_text(cast(:skills as jsonb)) skills
                where dataset_id=:dataset and meta->>'worker'=skills.key
                and meta->>'skill' is null
            """),
                dict(skills=json.dumps(skills), dataset=existing[0]["id"]),
            )
            s.commit()
        return
    if source == "public":
        df = retail()
        persist(
            s,
            id,
            "UCI Online Retail · GBP · positive sales from first 5,000 rows",
            source,
            apply_mapping(df, {str(k): str(k) for k in df.columns}),
            {"currency": "GBP"},
        )
    else:
        tables = generate(Config())
        folder = Path(".data/synthetic")
        folder.mkdir(parents=True, exist_ok=True)
        for key, table in tables.items():
            table.to_csv(folder / (key + ".csv"), index=False)
        data, plans, snapshots = adapt(tables)
        persist(s, id, "Site operations · INR", source, data, {}, plans, snapshots)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--synthetic-only", action="store_true")
    with Session(get_engine()) as session:
        seed(session, "synthetic")
        if not parser.parse_args().synthetic_only:
            seed(session, "public")
