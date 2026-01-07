"""remove_unique_constraint_on_queue_counts_hospital

Revision ID: c73a79269aab
Revises: ee317a468305
Create Date: 2025-10-07 15:54:34.145191

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c73a79269aab'
down_revision: Union[str, Sequence[str], None] = 'ee317a468305'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint('uq_queue_counts_hospital', 'queue_counts', type_='unique')


def downgrade() -> None:
    op.create_unique_constraint('uq_queue_counts_hospital', 'queue_counts', ['hospital_id'])
