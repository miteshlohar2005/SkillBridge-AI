"""Phase 2: Multi-tenant organizations and foundational tables

Revision ID: 001_phase2_organizations
Revises: a1b2c3d4e5f6
Create Date: 2026-12-14 17:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "001_phase2_organizations"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema with multi-tenant organizations and foundational tables."""
    # 1. Create organizations table
    op.create_table(
        "organizations",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("domain", name="uq_organizations_domain"),
    )

    # 2. Create organization memberships table
    op.create_table(
        "organization_memberships",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("organization_id", sa.Integer(), nullable=False, index=True),
        sa.Column("user_id", sa.Integer(), nullable=False, index=True),
        sa.Column("role", sa.String(length=50), nullable=False),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("organization_id", "user_id", name="uq_org_membership_user_org"),
    )


    # Update users after referenced tables exist.
    with op.batch_alter_table("users") as batch_op:

        batch_op.add_column(
            sa.Column(
                "organization_id",
                sa.Integer(),
                nullable=True,
            )
        )

        batch_op.add_column(
            sa.Column(
                "cohort_id",
                sa.Integer(),
                nullable=True,
            )
        )

        batch_op.create_index(
            "ix_users_organization_id",
            ["organization_id"],
            unique=False,
        )

        batch_op.create_index(
            "ix_users_cohort_id",
            ["cohort_id"],
            unique=False,
        )

        batch_op.create_foreign_key(
            "fk_users_organization_id_organizations",
            "organizations",
            ["organization_id"],
            ["id"],
            ondelete="SET NULL",
        )

        batch_op.create_foreign_key(
            "fk_users_cohort_id_college_cohorts",
            "college_cohorts",
            ["cohort_id"],
            ["id"],
            ondelete="SET NULL",
        )


    # 4. Create college_cohorts table
    op.create_table(
        "college_cohorts",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("organization_id", sa.Integer(), nullable=False, index=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("department", sa.String(length=255), nullable=True),
        sa.Column("graduation_year", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint (
            ["organization_id"],
            ["organizations.id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("organization_id", "name", name="uq_cohorts_org_name"),
    )

    # 5. Create departments table
    op.create_table(
        "departments",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("organization_id", sa.Integer(), nullable=False, index=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint (
            ["organization_id"],
            ["organizations.id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("organization_id", "code", name="uq_departments_org_code"),
    )

    # 6. Create skills table (canonical skill taxonomy)
    op.create_table(
        "skills",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("aliases", sa.JSON(), nullable=True, server_default="{}"),
        sa.Column("estimated_weeks", sa.Integer(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("name"),
    )

    # 7. Create resume_skills join table (M:N with proficiency and evidence)
    op.create_table(
        "resume_skills",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("resume_id", sa.Integer(), nullable=False, index=True),
        sa.Column("skill_id", sa.Integer(), nullable=False, index=True),
        sa.Column("proficiency_level", sa.String(length=50), nullable=True),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column("verified_by", sa.Integer(), nullable=True, index=True),
        sa.Column ("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column ("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column ("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint (
            ["resume_id"],
            ["resumes.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint (
            ["skill_id"],
            ["skills.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint (
            ["verified_by"],
            ["users.id"],
            ondelete="SET NULL",
        ),
        sa.UniqueConstraint ("resume_id", "skill_id", name="uq_resume_skill"),
    )

    # 8. Create job_skill_requirements table
    op.create_table(
        "job_skill_requirements",
        sa.Column ("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column ("job_id", sa.Integer(), nullable=False, index=True),
        sa.Column ("skill_id", sa.Integer(), nullable=False, index=True),
        sa.Column ("proficiency_required", sa.String(length=50), nullable=True),
        sa.Column ("importance_level", sa.String(length=20), nullable=True, server_default="medium"),
        sa.Column ("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column ("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint (
            ["job_id"],
            ["jobs.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint (
            ["skill_id"],
            ["skills.id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint ("job_id", "skill_id", name="uq_job_skill_requirements"),
    )

    # 9. Create audit_logs table
    op.create_table(
        "audit_logs",
        sa.Column ("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column ("actor_user_id", sa.Integer(), nullable=True, index=True),
        sa.Column ("organization_id", sa.Integer(), nullable=True, index=True),
        sa.Column ("action", sa.String(length=100), nullable=False),
        sa.Column ("resource_type", sa.String(length=50), nullable=False),
        sa.Column ("resource_id", sa.Integer(), nullable=True, index=True),
        sa.Column ("metadata_json", sa.JSON(), nullable=True),
        sa.Column ("ip_address", sa.String(45), nullable=True),
        sa.Column ("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint ("id", name="pk_audit_logs"),
    )

    # 10. Create industry_projects table
    op.create_table(
        "industry_projects",
        sa.Column ("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column ("organization_id", sa.Integer(), nullable=False, index=True),
        sa.Column ("title", sa.String(length=255), nullable=False),
        sa.Column ("description", sa.Text(), nullable=True),
        sa.Column ("required_skills_json", sa.JSON(), nullable=True),
        sa.Column ("duration_weeks", sa.Integer(), nullable=True),
        sa.Column ("status", sa.String(length=20), nullable=False, server_default="open"),
        sa.Column ("visibility", sa.String(length=20), nullable=False, server_default="public"),
        sa.Column ("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column ("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint (
            ["organization_id"],
            ["organizations.id"],
            ondelete="CASCADE",
        ),
    )



def downgrade() -> None:
    """Revert Phase 2 organization schema."""

    with op.batch_alter_table("users") as batch_op:

        batch_op.drop_constraint(
            "fk_users_organization_id_organizations",
            type_="foreignkey",
        )

        batch_op.drop_constraint(
            "fk_users_cohort_id_college_cohorts",
            type_="foreignkey",
        )

        batch_op.drop_index(
            "ix_users_organization_id"
        )

        batch_op.drop_index(
            "ix_users_cohort_id"
        )

        batch_op.drop_column("organization_id")

        batch_op.drop_column("cohort_id")

    op.drop_table("industry_projects")
    op.drop_table("audit_logs")
    op.drop_table("job_skill_requirements")
    op.drop_table("resume_skills")
    op.drop_table("skills")
    op.drop_table("departments")
    op.drop_table("college_cohorts")
    op.drop_table("organization_memberships")
    op.drop_table("organizations")
