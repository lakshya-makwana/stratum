from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.execute("""
 CREATE TABLE datasets(id uuid primary key,workspace_id uuid not null references workspaces,
 name text not null,source text not null,mapping jsonb not null,quality jsonb not null,
 capabilities jsonb not null,row_count integer not null,date_min date,date_max date,
 created_at timestamptz default now(),unique(workspace_id,name));
 CREATE TABLE records(id bigserial primary key,dataset_id uuid not null references datasets,
 occurred_on date not null,entity text not null,category text not null,
 kind text check(kind in ('cost','revenue')),amount numeric(14,2) check(amount>0),
 quantity numeric,unit text,meta jsonb);
 CREATE INDEX records_date ON records(dataset_id,occurred_on);
 CREATE INDEX records_entity ON records(dataset_id,entity);
 CREATE INDEX records_category ON records(dataset_id,category);
 CREATE TABLE category_settings(dataset_id uuid references datasets,category text,
 behaviour text not null check(behaviour in ('variable','fixed')),primary key(dataset_id,category));
 CREATE TABLE entity_plans(dataset_id uuid references datasets,entity text,contract_value numeric,
 budgeted_cost numeric,start_date date,planned_end date,primary key(dataset_id,entity));
 CREATE TABLE completion_snapshots(dataset_id uuid references datasets,entity text,as_of date,
 percent_complete numeric check(percent_complete between 0 and 100),
 primary key(dataset_id,entity,as_of));
 """)


def downgrade() -> None:
    op.execute("DROP TABLE completion_snapshots,entity_plans,category_settings,records,datasets")
