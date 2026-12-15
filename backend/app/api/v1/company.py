"""Company portal API endpoints enforcing company ownership and tenant isolation."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies.auth import require_roles
from app.dependencies.database import get_db
from app.models.job import Job
from app.models.user import User, UserRole
from app.repositories.organization_repository import OrganizationRepository
from app.schemas.job import JobResponse
from app.schemas.organization import CompanyProfileResponse

router = APIRouter(prefix="/company", tags=["Company Portal"])

org_repo = OrganizationRepository()


def _company_jobs_query(db: Session, current_user: User):
    if current_user.organization_id is not None:
        return db.query(Job).filter(
            (Job.organization_id == current_user.organization_id)
            | ((Job.organization_id.is_(None)) & (Job.created_by == current_user.id))
        )
    return db.query(Job).filter(Job.created_by == current_user.id)


@router.get("/profile", response_model=CompanyProfileResponse)
def get_company_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY, UserRole.ADMIN)),
):
    org = org_repo.resolve_user_org(db, current_user, expected_type="company")
    jobs = _company_jobs_query(db, current_user).all()
    open_jobs = [j for j in jobs if j.status == "open"]
    if not org:
        return CompanyProfileResponse(
            has_organization=False,
            job_count=len(jobs),
            open_job_count=len(open_jobs),
        )

    return CompanyProfileResponse(
        has_organization=True,
        organization_id=org.id,
        company_name=org.name,
        domain=org.domain,
        is_verified=org.is_verified,
        job_count=len(jobs),
        open_job_count=len(open_jobs),
    )


@router.get("/jobs", response_model=list[JobResponse])
def get_company_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY, UserRole.ADMIN)),
):
    """Return jobs owned by the caller's company organization or created by the caller."""
    return _company_jobs_query(db, current_user).order_by(Job.id.desc()).all()
