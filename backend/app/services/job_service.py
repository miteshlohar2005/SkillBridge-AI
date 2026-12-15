from sqlalchemy.orm import Session

from app.models.job import Job
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.job import JobCreate, JobUpdate
from app.services.job_analyzer import extract_job_skills
from app.services.job_matching import calculate_match
from app.services.resume_analyzer import extract_skills


class JobService:
    def __init__(self) -> None:
        self.repository = JobRepository()
        self.resume_repository = ResumeRepository()

    def create_job(
        self,
        db: Session,
        data: JobCreate,
        created_by: int | None = None,
        organization_id: int | None = None,
    ) -> Job:
        job = Job(
            title=data.title.strip(),
            company=data.company.strip(),
            description=data.description.strip(),
            location=data.location.strip() if data.location else None,
            experience_required=data.experience_required.strip() if data.experience_required else None,
            required_skills=data.required_skills or ", ".join(extract_job_skills(data.description)),
            created_by=created_by,
            organization_id=organization_id,
            status=data.status,
            visibility=data.visibility,
        )
        return self.repository.create(db, job)

    def get_job(self, db: Session, job_id: int) -> Job | None:
        return self.repository.get_by_id(db, job_id)

    def get_jobs(self, db: Session) -> list[Job]:
        return self.repository.get_all(db)

    def update_job(self, db: Session, job: Job, data: JobUpdate) -> Job:
        if data.title is not None:
            job.title = data.title.strip()
        if data.company is not None:
            job.company = data.company.strip()
        if data.description is not None:
            job.description = data.description.strip()
        if data.location is not None:
            job.location = data.location.strip() or None
        if data.experience_required is not None:
            job.experience_required = data.experience_required.strip() or None
        if data.required_skills is not None:
            job.required_skills = data.required_skills.strip() or None
        elif data.description is not None and not job.required_skills:
            job.required_skills = ", ".join(extract_job_skills(job.description))
        if data.status is not None:
            job.status = data.status
        if data.visibility is not None:
            job.visibility = data.visibility
        return self.repository.update(db, job)

    def delete_job(self, db: Session, job: Job) -> None:
        self.repository.delete(db, job)

    def get_job_skills(self, db: Session, job_id: int) -> list[str]:
        job = self.repository.get_by_id(db, job_id)
        if not job:
            raise ValueError("Job not found")
        if not job.required_skills:
            return []
        return [skill.strip() for skill in job.required_skills.split(",") if skill.strip()]

    def match_resume(
        self,
        db: Session,
        job_id: int,
        resume_id: int,
        user_id: int,
    ) -> dict:
        job = self.repository.get_by_id(db, job_id)
        if not job:
            raise ValueError("Job not found")

        resume = self.resume_repository.get_by_id(db, resume_id, user_id)
        if not resume:
            raise ValueError("Resume not found")

        resume_skills = extract_skills(resume.extracted_text or "")
        job_skills = self.get_job_skills(db, job_id)
        return calculate_match(resume_skills, job_skills)
