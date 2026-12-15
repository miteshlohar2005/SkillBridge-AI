from datetime import datetime, timezone
from enum import Enum

from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    String,
    Integer,
    ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.organization import Membership, CollegeCohort, Organization


class UserRole(str, Enum):
    STUDENT = "student"
    COMPANY = "company"
    COLLEGE = "college"
    ADMIN = "admin"


class ApprovalStatus(str, Enum):
    APPROVED = "approved"
    PENDING = "pending"
    REJECTED = "rejected"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        String(20), nullable=False, default=UserRole.STUDENT.value, server_default=UserRole.STUDENT.value
    )
    approval_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=ApprovalStatus.APPROVED.value,
        server_default=ApprovalStatus.APPROVED.value,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)
    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True
    )
    cohort_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("college_cohorts.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Relationships - viewonly prevents circular backref with Organization
    organization: Mapped["Organization | None"] = relationship(
        "Organization", foreign_keys=[organization_id], viewonly=True
    )
    cohort: Mapped["CollegeCohort | None"] = relationship(
        "CollegeCohort", back_populates="students", foreign_keys=[cohort_id]
    )