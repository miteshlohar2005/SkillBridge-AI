"""College portal API endpoints enforcing strict college tenant isolation."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.dependencies.auth import require_roles
from app.dependencies.database import get_db
from app.models.resume import Resume
from app.models.user import User, UserRole
from app.repositories.organization_repository import OrganizationRepository
from app.schemas.organization import (
    CollegeCohortCreate,
    CollegeCohortResponse,
    CollegeDepartmentCreate,
    CollegeDepartmentResponse,
    CollegeProfileResponse,
    CollegeStudentSummary,
)
from app.services.resume_analyzer import extract_skills

router = APIRouter(prefix="/college", tags=["College Portal"])

org_repo = OrganizationRepository()


def _require_college_org(db: Session, current_user: User):
    org = org_repo.resolve_user_org(db, current_user, expected_type="college")
    return org


@router.get("/profile", response_model=CollegeProfileResponse)
def get_college_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COLLEGE, UserRole.ADMIN)),
):
    org = _require_college_org(db, current_user)
    if not org:
        return CollegeProfileResponse(has_organization=False)

    departments = org_repo.list_departments(db, org.id)
    cohorts = org_repo.list_cohorts(db, org.id)
    students = org_repo.list_college_students(db, org.id)
    return CollegeProfileResponse(
        has_organization=True,
        organization_id=org.id,
        college_name=org.name,
        domain=org.domain,
        is_verified=org.is_verified,
        department_count=len(departments),
        cohort_count=len(cohorts),
        student_count=len(students),
    )


@router.get("/cohorts", response_model=list[CollegeCohortResponse])
def get_college_cohorts(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COLLEGE, UserRole.ADMIN)),
):
    org = _require_college_org(db, current_user)
    if not org:
        return []

    cohorts = org_repo.list_cohorts(db, org.id)
    counts = dict(
        db.query(User.cohort_id, func.count(User.id))
        .filter(User.organization_id == org.id, User.cohort_id.is_not(None))
        .group_by(User.cohort_id)
        .all()
    )
    return [
        CollegeCohortResponse(
            id=c.id,
            organization_id=c.organization_id,
            name=c.name,
            department=c.department,
            graduation_year=c.graduation_year,
            student_count=counts.get(c.id, 0),
            is_active=True,
            created_at=c.created_at,
        )
        for c in cohorts
    ]


@router.post("/cohorts", response_model=CollegeCohortResponse, status_code=201)
def create_college_cohort(
    data: CollegeCohortCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COLLEGE, UserRole.ADMIN)),
):
    org = _require_college_org(db, current_user)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="College account is not linked to an organization",
        )
    cohort = org_repo.create_cohort(
        db, org.id, name=data.name.strip(), department=data.department, graduation_year=data.graduation_year
    )
    return CollegeCohortResponse(
        id=cohort.id,
        organization_id=cohort.organization_id,
        name=cohort.name,
        department=cohort.department,
        graduation_year=cohort.graduation_year,
        student_count=0,
        is_active=True,
        created_at=cohort.created_at,
    )


@router.get("/departments", response_model=list[CollegeDepartmentResponse])
def get_college_departments(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COLLEGE, UserRole.ADMIN)),
):
    org = _require_college_org(db, current_user)
    if not org:
        return []

    departments = org_repo.list_departments(db, org.id)
    cohorts = org_repo.list_cohorts(db, org.id)
    cohort_counts = dict(
        db.query(User.cohort_id, func.count(User.id))
        .filter(User.organization_id == org.id, User.cohort_id.is_not(None))
        .group_by(User.cohort_id)
        .all()
    )

    dept_student_counts: dict[str, int] = {}
    for c in cohorts:
        if c.department:
            key = c.department.strip().lower()
            dept_student_counts[key] = dept_student_counts.get(key, 0) + cohort_counts.get(c.id, 0)

    return [
        CollegeDepartmentResponse(
            id=d.id,
            organization_id=d.organization_id,
            name=d.name,
            code=d.code,
            description=d.description,
            student_count=dept_student_counts.get(d.name.strip().lower(), 0),
            created_at=d.created_at,
        )
        for d in departments
    ]


@router.post("/departments", response_model=CollegeDepartmentResponse, status_code=201)
def create_college_department(
    data: CollegeDepartmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COLLEGE, UserRole.ADMIN)),
):
    org = _require_college_org(db, current_user)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="College account is not linked to an organization",
        )
    dept = org_repo.create_department(
        db,
        org.id,
        name=data.name.strip(),
        code=data.code.strip() if data.code else None,
        description=data.description.strip() if data.description else None,
    )
    return CollegeDepartmentResponse(
        id=dept.id,
        organization_id=dept.organization_id,
        name=dept.name,
        code=dept.code,
        description=dept.description,
        student_count=0,
        created_at=dept.created_at,
    )


@router.get("/students", response_model=list[CollegeStudentSummary])
def get_college_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COLLEGE, UserRole.ADMIN)),
):
    """List students belonging strictly to the caller's college organization."""
    org = _require_college_org(db, current_user)
    if not org:
        return []

    students = org_repo.list_college_students(db, org.id)
    student_ids = [s.id for s in students]
    skills_by_student: dict[int, set[str]] = {sid: set() for sid in student_ids}
    if student_ids:
        resumes = db.query(Resume).filter(Resume.user_id.in_(student_ids)).all()
        for res in resumes:
            if res.extracted_text:
                skills_by_student[res.user_id].update(extract_skills(res.extracted_text))

    return [
        CollegeStudentSummary(
            id=s.id,
            full_name=s.full_name,
            email=s.email,
            approval_status=s.approval_status,
            cohort_id=s.cohort_id,
            skills=sorted(skills_by_student.get(s.id, set())),
        )
        for s in students
    ]
