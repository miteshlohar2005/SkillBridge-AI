
"""Phase 2: Add organization ownership and job visibility.

Revision ID: 160c70af89be
Revises: 001_phase2_organizations
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "160c70af89be"

down_revision: Union[str, Sequence[str], None] = (
    "001_phase2_organizations"
)

branch_labels: Union[str, Sequence[str], None] = None

depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add only new Phase 2 job fields."""

    with op.batch_alter_table("jobs") as batch_op:

        batch_op.add_column(
            sa.Column(
                "organization_id",
                sa.Integer(),
                nullable=True,
            )
        )

        batch_op.add_column(
            sa.Column(
                "status",
                sa.String(length=20),
                nullable=False,
                server_default="open",
            )
        )

        batch_op.add_column(
            sa.Column(
                "visibility",
                sa.String(length=20),
                nullable=False,
                server_default="public",
            )
        )

        batch_op.create_index(
            "ix_jobs_organization_id",
            ["organization_id"],
            unique=False,
        )

        batch_op.create_foreign_key(
            "fk_jobs_organization_id_organizations",
            "organizations",
            ["organization_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    """Remove only fields introduced by this revision."""

    with op.batch_alter_table("jobs") as batch_op:

        batch_op.drop_constraint(
            "fk_jobs_organization_id_organizations",
            type_="foreignkey",
        )

        batch_op.drop_index(
            "ix_jobs_organization_id"
        )

        batch_op.drop_column("visibility")

        batch_op.drop_column("status")

        batch_op.drop_column("organization_id")
