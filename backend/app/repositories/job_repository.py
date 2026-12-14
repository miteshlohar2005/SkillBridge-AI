from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job


class JobRepository:
    def create(self, db: Session, job: Job) -> Job:
        db.add(job)
        db.commit()
        db.refresh(job)
        return job

    def get_all(self, db: Session) -> list[Job]:
        return list(db.execute(select(Job).order_by(Job.id.desc())).scalars().all())

    def get_by_id(self, db: Session, job_id: int) -> Job | None:
        return db.get(Job, job_id)

    def update(self, db: Session, job: Job) -> Job:
        db.commit()
        db.refresh(job)
        return job

    def delete(self, db: Session, job: Job) -> None:
        db.delete(job)
        db.commit()
