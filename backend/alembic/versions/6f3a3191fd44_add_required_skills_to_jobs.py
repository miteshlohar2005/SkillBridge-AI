"""Add required skills to jobs

Revision ID: 6f3a3191fd44
Revises: db51b971b426
Create Date: 2026-08-19 15:59:56.599211

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6f3a3191fd44'
down_revision: Union[str, Sequence[str], None] = 'db51b971b426'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('jobs') as batch_op:
        batch_op.add_column(sa.Column('required_skills', sa.String(length=255), nullable=True))
        batch_op.alter_column(
            'location',
            existing_type=sa.VARCHAR(length=255),
            nullable=True,
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('jobs') as batch_op:
        batch_op.alter_column(
            'location',
            existing_type=sa.VARCHAR(length=255),
            nullable=False,
        )
        batch_op.drop_column('required_skills')
