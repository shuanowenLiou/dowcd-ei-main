"""create_latest_queue_counts_view

Revision ID: 50133e1a3eed
Revises: c73a79269aab
Create Date: 2025-10-07 15:57:19.165876

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '50133e1a3eed'
down_revision: Union[str, Sequence[str], None] = 'c73a79269aab'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create latest_queue_counts view."""
    op.execute("""
        CREATE VIEW latest_queue_counts AS
        SELECT DISTINCT ON (hospital_id)
            id,
            hospital_id,
            user_id,
            count,
            created_at,
            updated_at
        FROM queue_counts
        ORDER BY hospital_id, updated_at DESC
    """)


def downgrade() -> None:
    """Drop latest_queue_counts view."""
    op.execute("DROP VIEW IF EXISTS latest_queue_counts")
