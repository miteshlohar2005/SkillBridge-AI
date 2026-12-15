from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.organization import Membership
from app.models.user import ApprovalStatus, User


class UserRepository:
    def get_by_email(self, db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email).first()

    def get_by_id(self, db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, db: Session, email: str) -> User | None:
        return self.get_by_email(db, email)

    def get_user_by_id(self, db: Session, user_id: int) -> User | None:
        return self.get_by_id(db, user_id)

    def list_pending_approvals(self, db: Session) -> list[User]:
        return (
            db.query(User)
            .options(joinedload(User.organization))
            .filter(User.approval_status == ApprovalStatus.PENDING.value)
            .order_by(User.id.asc())
            .all()
        )

    def list_all(self, db: Session, skip: int = 0, limit: int = 50) -> list[User]:
        return (
            db.query(User)
            .options(joinedload(User.organization))
            .order_by(User.id.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_organization(self, db: Session, org_id: int) -> list[User]:
        member_ids = [
            row[0]
            for row in db.query(Membership.user_id)
            .filter(Membership.organization_id == org_id, Membership.is_active == True)
            .all()
        ]
        if member_ids:
            return (
                db.query(User)
                .filter((User.organization_id == org_id) | (User.id.in_(member_ids)))
                .order_by(User.id.asc())
                .all()
            )
        return (
            db.query(User)
            .filter(User.organization_id == org_id)
            .order_by(User.id.asc())
            .all()
        )

    def count_by_role(self, db: Session) -> dict[str, int]:
        rows = db.query(User.role, func.count(User.id)).group_by(User.role).all()
        return {role: count for role, count in rows}

    def count_pending(self, db: Session) -> int:
        return (
            db.query(func.count(User.id))
            .filter(User.approval_status == ApprovalStatus.PENDING.value)
            .scalar()
            or 0
        )

    def create(self, db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, user: User) -> User:
        db.commit()
        db.refresh(user)
        return user
