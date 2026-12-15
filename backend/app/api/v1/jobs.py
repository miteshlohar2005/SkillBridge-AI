from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user, require_roles
from app.dependencies.database import get_db
from app.models.user import User, UserRole
from app.schemas.job import (
    CareerAdviceResponse,
    CareerAnalysisResponse,
    CareerAssistantRequest,
    CareerAssistantResponse,
    JobCreate,
    JobMatchResponse,
    JobResponse,
    JobUpdate,
)
from app.services.ai_service import (
    AIConfigurationError,
    AIRateLimitError,
    AIServiceError,
    generate_career_advice,
)
from app.services.career_analysis import analyze_career_fit
from app.services.career_assistant import generate_career_assistant_response
from app.services.job_service import JobService
from app.services.resume_analyzer import extract_skills

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)

job_service = JobService()


def _ensure_job_mutable(job, current_user: User) -> None:
    if current_user.role == UserRole.ADMIN.value:
        return
    if job.created_by == current_user.id:
        return
    if (
        current_user.organization_id is not None
        and job.organization_id is not None
        and job.organization_id == current_user.organization_id
    ):
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to modify this job posting",
    )


def _load_job_and_resume_skills(
    db: Session,
    job_id: int,
    resume_id: int,
    user_id: int,
) -> tuple[list[str], list[str]]:
    job = job_service.repository.get_by_id(db, job_id)
    if not job:
        raise ValueError("Job not found")

    resume = job_service.resume_repository.get_by_id(db, resume_id, user_id)
    if not resume:
        raise ValueError("Resume not found")

    resume_skills = extract_skills(resume.extracted_text or "")
    job_skills = job_service.get_job_skills(db, job_id)
    return resume_skills, job_skills


@router.post("/", response_model=JobResponse, status_code=201)
def create_job(
    data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY, UserRole.ADMIN)),
):
    return job_service.create_job(
        db,
        data,
        created_by=current_user.id,
        organization_id=current_user.organization_id,
    )


@router.get("/", response_model=list[JobResponse])
def get_jobs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return job_service.get_jobs(db)


@router.get("/{job_id}/skills", response_model=list[str])
def get_job_skills(
    job_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    try:
        return job_service.get_job_skills(db, job_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    job = job_service.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    data: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY, UserRole.ADMIN)),
):
    job = job_service.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    _ensure_job_mutable(job, current_user)
    return job_service.update_job(db, job, data)


@router.delete("/{job_id}", status_code=204)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY, UserRole.ADMIN)),
):
    job = job_service.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    _ensure_job_mutable(job, current_user)
    job_service.delete_job(db, job)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{job_id}/match/{resume_id}", response_model=JobMatchResponse)
def match_job(
    job_id: int,
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    try:
        return job_service.match_resume(db, job_id, resume_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/{job_id}/career-analysis/{resume_id}", response_model=CareerAnalysisResponse)
def career_analysis(
    job_id: int,
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    try:
        resume_skills, job_skills = _load_job_and_resume_skills(
            db, job_id, resume_id, current_user.id
        )
        return analyze_career_fit(resume_skills, job_skills)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/{job_id}/ai-advice/{resume_id}", response_model=CareerAdviceResponse)
def ai_career_advice(
    job_id: int,
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    try:
        resume_skills, job_skills = _load_job_and_resume_skills(
            db, job_id, resume_id, current_user.id
        )
        advice = generate_career_advice(resume_skills, job_skills)
        return {"advice": advice}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except AIConfigurationError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except AIRateLimitError as exc:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc))
    except (AIServiceError, RuntimeError) as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.post("/{job_id}/assistant/{resume_id}", response_model=CareerAssistantResponse)
def career_assistant(
    job_id: int,
    resume_id: int,
    payload: CareerAssistantRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.ADMIN)),
):
    try:
        resume_skills, job_skills = _load_job_and_resume_skills(
            db, job_id, resume_id, current_user.id
        )
        answer = generate_career_assistant_response(
            payload.question,
            resume_skills,
            job_skills,
        )
        return {"answer": answer}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except AIConfigurationError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except AIRateLimitError as exc:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc))
    except (AIServiceError, RuntimeError) as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
