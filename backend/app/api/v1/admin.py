from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.dependencies.auth import require_roles
from app.dependencies.database import get_db
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import ApprovalStatus, User, UserRole
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.user_repository import UserRepository
from app.schemas.organization import AdminStatisticsResponse, OrganizationResponse
from app.schemas.user import AdminRoleUpdate, UserResponse

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)

user_repository = UserRepository()
org_repository = OrganizationRepository()


def _serialize_user(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=UserRole(user.role),
        approval_status=ApprovalStatus(user.approval_status),
        is_active=user.is_active,
        organization_id=user.organization_id,
        organization_name=user.organization.name if user.organization else None,
        cohort_id=user.cohort_id,
        created_at=user.created_at,
    )


@router.get("/statistics", response_model=AdminStatisticsResponse)
def get_admin_statistics(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    org_summary = org_repository.count_summary(db)
    role_counts = user_repository.count_by_role(db)
    pending_approvals = user_repository.count_pending(db)
    total_jobs = db.query(func.count(Job.id)).scalar() or 0
    total_resumes = db.query(func.count(Resume.id)).scalar() or 0
    total_users = sum(role_counts.values())

    return AdminStatisticsResponse(
        total_organizations=org_summary["total"],
        total_companies=org_summary["companies"],
        total_colleges=org_summary["colleges"],
        verified_organizations=org_summary["verified"],
        pending_approvals=pending_approvals,
        total_users=total_users,
        total_students=role_counts.get(UserRole.STUDENT.value, 0),
        total_company_users=role_counts.get(UserRole.COMPANY.value, 0),
        total_college_users=role_counts.get(UserRole.COLLEGE.value, 0),
        total_admins=role_counts.get(UserRole.ADMIN.value, 0),
        total_jobs=total_jobs,
        total_resumes=total_resumes,
    )


@router.get("/organizations", response_model=list[OrganizationResponse])
def list_all_organizations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    orgs = org_repository.list_all(db, skip=skip, limit=limit)
    return [
        OrganizationResponse(
            id=org.id,
            name=org.name,
            type=org.type,
            domain=org.domain,
            is_verified=org.is_verified,
            member_count=org_repository.get_member_count(db, org.id),
            created_at=org.created_at,
            updated_at=org.updated_at,
        )
        for org in orgs
    ]


@router.post("/organizations/{org_id}/verify", response_model=OrganizationResponse)
def verify_organization(
    org_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    org = org_repository.get_by_id(db, org_id)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    updated = org_repository.update(db, org, {"is_verified": True})
    return OrganizationResponse(
        id=updated.id,
        name=updated.name,
        type=updated.type,
        domain=updated.domain,
        is_verified=updated.is_verified,
        member_count=org_repository.get_member_count(db, updated.id),
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


@router.get("/users", response_model=list[UserResponse])
def list_all_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    users = user_repository.list_all(db, skip=skip, limit=limit)
    return [_serialize_user(user) for user in users]


@router.get("/users/pending", response_model=list[UserResponse])
def list_pending_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return [_serialize_user(user) for user in user_repository.list_pending_approvals(db)]


@router.post("/users/{user_id}/approve", response_model=UserResponse)
def approve_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = user_repository.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.approval_status = ApprovalStatus.APPROVED.value
    user.is_active = True
    return _serialize_user(user_repository.update(db, user))


@router.post("/users/{user_id}/reject", response_model=UserResponse)
def reject_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = user_repository.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.approval_status = ApprovalStatus.REJECTED.value
    user.is_active = False
    return _serialize_user(user_repository.update(db, user))


@router.patch("/users/{user_id}/role", response_model=UserResponse)
def update_user_role(
    user_id: int,
    payload: AdminRoleUpdate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = user_repository.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.id == admin_user.id and payload.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot demote themselves",
        )

    user.role = payload.role.value
    return _serialize_user(user_repository.update(db, user))
