"""create users hospitals queue_counts tables

Revision ID: 3680089cba9a
Revises: 094c2df2aa77
Create Date: 2025-09-30 16:42:56.369924

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3680089cba9a'
down_revision: Union[str, Sequence[str], None] = '094c2df2aa77'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES_HAVE_UPDATED_AT = ["users", "hospitals", "queue_counts"]

def upgrade() -> None:
    # users
    op.alter_column("users", "id",
                    existing_type=sa.Integer(),
                    type_=sa.BigInteger(),
                    existing_nullable=False,)
    op.add_column("users", sa.Column("account", sa.String(255), nullable=False))
    op.add_column("users", sa.Column("password", sa.String(255), nullable=False))
    op.add_column("users", sa.Column("role_id", sa.BigInteger(), nullable=False))
    op.add_column("users", sa.Column("hospital_id", sa.BigInteger(), nullable=True))
    op.add_column("users", sa.Column("created_at", sa.DateTime(timezone=True),
                                        server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False))
    op.add_column("users", sa.Column("updated_at", sa.DateTime(timezone=True),
                                        server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False))
    op.create_unique_constraint("uq_users_account", "users", ["account"])

    # hospitals
    op.create_table(
        "hospitals",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("address", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"),
                    nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"),
                    nullable=False),
    )

    # queue_counts
    op.create_table(
        "queue_counts",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("hospitalId", sa.BigInteger(), nullable=False),
        sa.Column("userId", sa.BigInteger(), nullable=False),
        sa.Column("count", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"),
                    nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"),
                    nullable=False),
    )

    # trigger auto-update of updated_at
    op.execute("""
        CREATE OR REPLACE FUNCTION fn_touch_updated_at()
        RETURNS trigger AS $$
        BEGIN
            NEW.updated_at := CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    for table in TABLES_HAVE_UPDATED_AT:
        op.execute(f"""
            CREATE TRIGGER trg_{table}_updated_at
            BEFORE UPDATE ON {sa.sql.text(table)}
            FOR EACH ROW
            EXECUTE FUNCTION fn_touch_updated_at();
        """)


def downgrade() -> None:
    for table in TABLES_HAVE_UPDATED_AT:
        op.execute(f'DROP TRIGGER IF EXISTS trg_{table}_updated_at ON {sa.sql.text(table)};')
    op.execute("DROP FUNCTION IF EXISTS fn_touch_updated_at();")

    op.drop_table("queue_counts")

    op.drop_constraint("uq_users_account", "users", type_="unique")
    op.drop_column("users", "updated_at")
    op.drop_column("users", "created_at")
    op.drop_column("users", "hospital_id")
    op.drop_column("users", "role_id")
    op.drop_column("users", "password")
    op.drop_column("users", "account")
    op.alter_column(
        "users", "id",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    op.drop_table("hospitals")
