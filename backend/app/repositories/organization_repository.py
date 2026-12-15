"""Repository for organization, membership, cohort, and department data access."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.organization import CollegeCohort, Department, Membership, Organization
from app.models.user import User, UserRole


class OrganizationRepository:
    """Repository for organization model operations."""

    def create(self, db: Session, data: dict) -> Organization:
        stmt = select(Organization).where(Organization.name == data["name"])
        if db.execute(stmt).scalar_one_or_none():
            raise ValueError(f"Organization with name '{data['name']}' already exists")

        organization = Organization(
            name=data["name"],
            type=data["type"],
            domain=data.get("domain"),
            is_verified=data.get("is_verified", False),
        )
        db.add(organization)
        db.commit()
        db.refresh(organization)
        return organization

    def get_by_id(self, db: Session, org_id: int) -> Organization | None:
        return db.execute(select(Organization).where(Organization.id == org_id)).scalar_one_or_none()

    def get_by_name(self, db: Session, name: str) -> Organization | None:
        return db.execute(select(Organization).where(Organization.name == name)).scalar_one_or_none()

    def list_all(self, db: Session, skip: int = 0, limit: int = 50) -> list[Organization]:
        stmt = select(Organization).order_by(Organization.id.asc()).offset(skip).limit(limit)
        return list(db.execute(stmt).scalars().all())

    def count_summary(self, db: Session) -> dict[str, int]:
        total = db.query(func.count(Organization.id)).scalar() or 0
        companies = (
            db.query(func.count(Organization.id))
            .filter(Organization.type == "company")
            .scalar()
            or 0
        )
        colleges = (
            db.query(func.count(Organization.id))
            .filter(Organization.type == "college")
            .scalar()
            or 0
        )
        verified = (
            db.query(func.count(Organization.id))
            .filter(Organization.is_verified == True)
            .scalar()
            or 0
        )
        return {
            "total": total,
            "companies": companies,
            "colleges": colleges,
            "verified": verified,
        }

    def get_member_count(self, db: Session, org_id: int) -> int:
        membership_users = {
            row[0]
            for row in db.query(Membership.user_id)
            .filter(Membership.organization_id == org_id, Membership.is_active == True)
            .all()
        }
        direct_users = {
            row[0]
            for row in db.query(User.id).filter(User.organization_id == org_id).all()
        }
        return len(membership_users | direct_users)

    def get_by_user(self, db: Session, user_id: int) -> list[Organization]:
        stmt = (
            select(Organization)
            .join(Membership, Organization.id == Membership.organization_id)
            .where(Membership.user_id == user_id)
            .where(Membership.is_active == True)
        )
        orgs = list(db.execute(stmt).scalars().all())

        user = db.get(User, user_id)
        if user and user.organization_id and all(o.id != user.organization_id for o in orgs):
            direct_org = self.get_by_id(db, user.organization_id)
            if direct_org:
                orgs.append(direct_org)
        return orgs

    def resolve_user_org(self, db: Session, user: User, expected_type: str | None = None) -> Organization | None:
        """Resolve the single primary organization for a company or college user."""
        if user.organization_id:
            org = self.get_by_id(db, user.organization_id)
            if org and (expected_type is None or org.type == expected_type):
                return org

        orgs = self.get_by_user(db, user.id)
        for org in orgs:
            if expected_type is None or org.type == expected_type:
                return org
        return None

    def update(self, db: Session, organization: Organization, data: dict) -> Organization:
        for key, value in data.items():
            if hasattr(organization, key) and value is not None:
                setattr(organization, key, value)
        db.commit()
        db.refresh(organization)
        return organization

    def delete(self, db: Session, organization: Organization) -> None:
        db.delete(organization)
        db.commit()

    def list_cohorts(self, db: Session, org_id: int) -> list[CollegeCohort]:
        stmt = (
            select(CollegeCohort)
            .where(CollegeCohort.organization_id == org_id)
            .order_by(CollegeCohort.graduation_year.desc(), CollegeCohort.name.asc())
        )
        return list(db.execute(stmt).scalars().all())

    def create_cohort(
        self,
        db: Session,
        org_id: int,
        name: str,
        department: str | None = None,
        graduation_year: int | None = None,
    ) -> CollegeCohort:
        cohort = CollegeCohort(
            organization_id=org_id,
            name=name,
            department=department,
            graduation_year=graduation_year,
        )
        db.add(cohort)
        db.commit()
        db.refresh(cohort)
        return cohort

    def list_departments(self, db: Session, org_id: int) -> list[Department]:
        stmt = (
            select(Department)
            .where(Department.organization_id == org_id)
            .order_by(Department.name.asc())
        )
        return list(db.execute(stmt).scalars().all())

    def create_department(
        self,
        db: Session,
        org_id: int,
        name: str,
        code: str | None = None,
        description: str | None = None,
    ) -> Department:
        dept = Department(
            organization_id=org_id,
            name=name,
            code=code,
            description=description,
        )
        db.add(dept)
        db.commit()
        db.refresh(dept)
        return dept

    def list_college_students(self, db: Session, org_id: int) -> list[User]:
        stmt = (
            select(User)
            .where(User.organization_id == org_id, User.role == UserRole.STUDENT.value)
            .order_by(User.full_name.asc())
        )
        return list(db.execute(stmt).scalars().all())


class MembershipRepository:
    """Repository for membership model operations."""

    def create(self, db: Session, organization_id: int, user_id: int, role: str) -> Membership:
        stmt = select(Membership).where(
            Membership.organization_id == organization_id,
            Membership.user_id == user_id,
        )
        if db.execute(stmt).scalar_one_or_none():
            raise ValueError(
                f"User {user_id} is already a member of organization {organization_id}"
            )

        membership = Membership(
            organization_id=organization_id,
            user_id=user_id,
            role=role,
        )
        db.add(membership)
        db.commit()
        db.refresh(membership)
        return membership

    def get_by_id(self, db: Session, membership_id: int) -> Membership | None:
        return db.execute(select(Membership).where(Membership.id == membership_id)).scalar_one_or_none()

    def get_by_organization(self, db: Session, organization_id: int) -> list[Membership]:
        stmt = select(Membership).where(
            Membership.organization_id == organization_id,
            Membership.is_active == True,
        )
        return list(db.execute(stmt).scalars().all())

    def get_by_organization_user(
        self, db: Session, organization_id: int, user_id: int
    ) -> Membership | None:
        stmt = select(Membership).where(
            Membership.organization_id == organization_id,
            Membership.user_id == user_id,
        )
        return db.execute(stmt).scalar_one_or_none()

    def update(self, db: Session, membership: Membership, role: str | None = None) -> Membership:
        if role is not None:
            membership.role = role
        db.commit()
        db.refresh(membership)
        return membership

    def delete(self, db: Session, membership: Membership) -> None:
        membership.is_active = False
        db.commit()
