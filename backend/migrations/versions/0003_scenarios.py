from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE scenarios (
            id uuid PRIMARY KEY,
            dataset_id uuid NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
            name varchar(100) NOT NULL,
            assumptions jsonb NOT NULL,
            result jsonb NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (dataset_id, name)
        );
        CREATE INDEX scenarios_created ON scenarios(dataset_id, created_at DESC, id);
    """)


def downgrade() -> None:
    op.drop_table("scenarios")
