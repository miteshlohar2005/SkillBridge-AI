from sqlalchemy.orm import Session

from app.models.user import ApprovalStatus, User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate
from app.utils.security import create_access_token, hash_password, verify_password


class ForbiddenRoleError(ValueError):
    """Raised when a caller attempts to self-assign a privileged role."""


class AccountStatusError(ValueError):
    """Raised when an unapproved or inactive account attempts to log in."""


class AuthService:
    def __init__(self) -> None:
        self.user_repository = UserRepository()

    def register_user(self, db: Session, user_create: UserCreate) -> User:
        requested_role = user_create.role
        if requested_role == UserRole.ADMIN:
            raise ForbiddenRoleError("Administrator accounts cannot be self-registered.")

        existing_user = self.user_repository.get_by_email(db, user_create.email.lower().strip())
        if existing_user:
            raise ValueError("User with this email already exists.")

        if requested_role in {UserRole.COMPANY, UserRole.COLLEGE}:
            approval_status = ApprovalStatus.PENDING.value
            is_active = False
        else:
            approval_status = ApprovalStatus.APPROVED.value
            is_active = True

        new_user = User(
            full_name=user_create.full_name.strip(),
            email=user_create.email.lower().strip(),
            password=hash_password(user_create.password),
            role=requested_role.value,
            approval_status=approval_status,
            is_active=is_active,
        )

        return self.user_repository.create(db, new_user)

    def login(self, db: Session, email: str, password: str) -> str:
        user = self.user_repository.get_by_email(db, email.lower().strip())
        if not user or not verify_password(password, user.password):
            raise ValueError("Invalid email or password.")

        if user.approval_status == ApprovalStatus.PENDING.value:
            raise AccountStatusError("Account is pending administrator approval.")

        if user.approval_status == ApprovalStatus.REJECTED.value:
            raise AccountStatusError("Account registration was rejected.")

        if not user.is_active:
            raise AccountStatusError("User account is inactive.")

        return create_access_token(user.id, role=user.role)
