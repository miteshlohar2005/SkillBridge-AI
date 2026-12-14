"""Phase 1 RBAC foundation and schema hardening

Revision ID: a1b2c3d4e5f6
Revises: 6f3a3191fd44
Create Date: 2026-12-14 16:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "6f3a3191fd44"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema with RBAC fields, widened columns, and timestamps."""
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("role", sa.String(length=20), nullable=False, server_default="student")
        )
        batch_op.add_column(
            sa.Column("approval_status", sa.String(length=20), nullable=False, server_default="approved")
        )
        batch_op.add_column(
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            )
        )

    with op.batch_alter_table("resumes") as batch_op:
        batch_op.alter_column(
            "original_filename",
            existing_type=sa.String(length=100),
            type_=sa.String(length=255),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "stored_filename",
            existing_type=sa.String(length=100),
            type_=sa.String(length=255),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "file_path",
            existing_type=sa.String(length=200),
            type_=sa.String(length=500),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "created_at",
            existing_type=sa.Date(),
            type_=sa.DateTime(timezone=True),
            existing_nullable=False,
        )
        batch_op.create_index("ix_resumes_user_id", ["user_id"], unique=False)

    op.execute("UPDATE resumes SET status = 'processed' WHERE status = 'Processed'")

    with op.batch_alter_table("jobs") as batch_op:
        batch_op.alter_column(
            "required_skills",
            existing_type=sa.String(length=255),
            type_=sa.Text(),
            existing_nullable=True,
        )
        batch_op.add_column(sa.Column("created_by", sa.Integer(), nullable=True))
        batch_op.add_column(
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            )
        )
        batch_op.create_index("ix_jobs_created_by", ["created_by"], unique=False)
        batch_op.create_foreign_key(
            "fk_jobs_created_by_users",
            "users",
            ["created_by"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    """Revert Phase 1 schema changes."""
    with op.batch_alter_table("jobs") as batch_op:
        batch_op.drop_constraint("fk_jobs_created_by_users", type_="foreignkey")
        batch_op.drop_index("ix_jobs_created_by")
        batch_op.drop_column("created_at")
        batch_op.drop_column("created_by")
        batch_op.alter_column(
            "required_skills",
            existing_type=sa.Text(),
            type_=sa.String(length=255),
            existing_nullable=True,
        )

    with op.batch_alter_table("resumes") as batch_op:
        batch_op.drop_index("ix_resumes_user_id")
        batch_op.alter_column(
            "created_at",
            existing_type=sa.DateTime(timezone=True),
            type_=sa.Date(),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "file_path",
            existing_type=sa.String(length=500),
            type_=sa.String(length=200),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "stored_filename",
            existing_type=sa.String(length=255),
            type_=sa.String(length=100),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "original_filename",
            existing_type=sa.String(length=255),
            type_=sa.String(length=100),
            existing_nullable=False,
        )

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("updated_at")
        batch_op.drop_column("created_at")
        batch_op.drop_column("approval_status")
        batch_op.drop_column("role")
