import argparse
import getpass
import sys

from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.user import ApprovalStatus, User, UserRole
from app.repositories.user_repository import UserRepository
from app.utils.security import hash_password


def provision_admin(db: Session, full_name: str, email: str, password: str) -> User:
    """Create or promote an administrator account via an explicit server-side operation."""
    if len(password) < 12:
        raise ValueError("Administrator password must be at least 12 characters long.")

    repo = UserRepository()
    normalized_email = email.lower().strip()
    existing = repo.get_by_email(db, normalized_email)
    if existing:
        existing.role = UserRole.ADMIN.value
        existing.approval_status = ApprovalStatus.APPROVED.value
        existing.is_active = True
        existing.password = hash_password(password)
        return repo.update(db, existing)

    admin = User(
        full_name=full_name.strip(),
        email=normalized_email,
        password=hash_password(password),
        role=UserRole.ADMIN.value,
        approval_status=ApprovalStatus.APPROVED.value,
        is_active=True,
    )
    return repo.create(db, admin)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SkillBridge AI administration CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    create_cmd = sub.add_parser("create-admin", help="Provision or promote an ADMIN user")
    create_cmd.add_argument("--full-name", required=True, help="Full name of the administrator")
    create_cmd.add_argument("--email", required=True, help="Email address of the administrator")
    create_cmd.add_argument(
        "--password",
        default=None,
        help="Password (omit to enter interactively without shell history exposure)",
    )

    args = parser.parse_args(argv)
    if args.command == "create-admin":
        password = args.password or getpass.getpass("Admin password (min 12 chars): ")
        db = SessionLocal()
        try:
            admin = provision_admin(db, args.full_name, args.email, password)
            print(f"Provisioned admin user id={admin.id} email={admin.email}")
        finally:
            db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
