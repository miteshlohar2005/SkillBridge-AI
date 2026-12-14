from sqlalchemy.orm import Session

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
            .filter(User.approval_status == ApprovalStatus.PENDING.value)
            .order_by(User.id.asc())
            .all()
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
