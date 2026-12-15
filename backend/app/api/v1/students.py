"""Student portal API endpoints backed by real resumes, jobs, and skill taxonomy."""

from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.dependencies.auth import require_roles
from app.dependencies.database import get_db
from app.models.job import Job
from app.models.user import User, UserRole
from app.repositories.resume_repository import ResumeRepository
from app.services.career_analysis import analyze_career_fit
from app.services.job_service import JobService
from app.services.resume_analyzer import extract_skills
from app.services.skill_taxonomy import get_skill_category

router = APIRouter(prefix="/students", tags=["Student Portal"])

resume_repo = ResumeRepository()
job_service = JobService()


class StudentProfileSummary(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    approval_status: str
    organization_name: str | None = None
    cohort_name: str | None = None
    resume_count: int = 0
    last_resume_processed: datetime | None = None
    skills: list[str] = []


class StudentSkillsResponse(BaseModel):
    skills: list[str]
    categories: dict[str, list[str]]
    proficiency: dict[str, str]
    resume_count: int


class StudentJobMatchItem(BaseModel):
    job_id: int
    title: str
    company: str
    location: str | None = None
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]


class StudentSkillGapResponse(BaseModel):
    matched: list[str]
    missing: list[str]
    gap_count: int
    match_score: float
    recommendations: list[str]
    jobs_analyzed: int


def _collect_student_skills(db: Session, user_id: int) -> tuple[list, list[str]]:
    resumes = resume_repo.get_by_user(db, user_id)
    skill_set: set[str] = set()
    for res in resumes:
        if res.extracted_text:
            skill_set.update(extract_skills(res.extracted_text))
    return resumes, sorted(skill_set)


@router.get("/me/profile", response_model=StudentProfileSummary)
def get_my_student_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    resumes, skills = _collect_student_skills(db, current_user.id)
    last_processed = max((r.created_at for r in resumes if r.created_at), default=None)
    return StudentProfileSummary(
        id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role,
        approval_status=current_user.approval_status,
        organization_name=current_user.organization.name if current_user.organization else None,
        cohort_name=current_user.cohort.name if current_user.cohort else None,
        resume_count=len(resumes),
        last_resume_processed=last_processed,
        skills=skills,
    )


@router.get("/me/skills", response_model=StudentSkillsResponse)
def get_my_student_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    resumes, skills = _collect_student_skills(db, current_user.id)
    categories: dict[str, list[str]] = {}
    proficiency: dict[str, str] = {}
    for skill in skills:
        cat = get_skill_category(skill) or "other"
        categories.setdefault(cat, []).append(skill)
        proficiency[skill] = "evidenced"
    return StudentSkillsResponse(
        skills=skills,
        categories=categories,
        proficiency=proficiency,
        resume_count=len(resumes),
    )


@router.get("/me/job-matches", response_model=list[StudentJobMatchItem])
def get_my_job_matches(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    _, student_skills = _collect_student_skills(db, current_user.id)
    if not student_skills:
        return []

    jobs = db.query(Job).filter(Job.status == "open").order_by(Job.id.desc()).all()
    matches: list[StudentJobMatchItem] = []
    for job in jobs:
        job_skills = job_service.get_job_skills(db, job.id) or extract_skills(job.description)
        if not job_skills:
            continue
        fit = analyze_career_fit(student_skills, job_skills)
        matches.append(
            StudentJobMatchItem(
                job_id=job.id,
                title=job.title,
                company=job.company,
                location=job.location,
                match_score=fit["match_score"],
                matched_skills=fit["matched_skills"],
                missing_skills=fit["missing_skills"],
            )
        )
    matches.sort(key=lambda m: m.match_score, reverse=True)
    return matches


@router.get("/me/skill-gap", response_model=StudentSkillGapResponse)
def get_my_skill_gap(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    _, student_skills = _collect_student_skills(db, current_user.id)
    jobs = db.query(Job).filter(Job.status == "open").all()
    demand_counts: dict[str, int] = {}
    analyzed_jobs = 0
    for job in jobs:
        skills = job_service.get_job_skills(db, job.id) or extract_skills(job.description)
        if not skills:
            continue
        analyzed_jobs += 1
        for s in skills:
            demand_counts[s] = demand_counts.get(s, 0) + 1

    if not demand_counts:
        return StudentSkillGapResponse(
            matched=student_skills,
            missing=[],
            gap_count=0,
            match_score=0.0,
            recommendations=[],
            jobs_analyzed=0,
        )

    fit = analyze_career_fit(student_skills, list(demand_counts.keys()))
    sorted_missing = sorted(
        fit["missing_skills"],
        key=lambda skill_lower: max(
            (cnt for name, cnt in demand_counts.items() if name.lower() == skill_lower),
            default=0,
        ),
        reverse=True,
    )
    recommendations = [
        f"Prioritize '{skill}' (requested across open job postings)."
        for skill in sorted_missing[:5]
    ]
    return StudentSkillGapResponse(
        matched=fit["matched_skills"],
        missing=fit["missing_skills"],
        gap_count=fit["skill_gap_count"],
        match_score=fit["match_score"],
        recommendations=recommendations,
        jobs_analyzed=analyzed_jobs,
    )
