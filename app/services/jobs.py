from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import JobError
from app.models.job import Job


def create_job_service(user_id, session: Session, job):
    if job.url is not None:
        job.url = str(job.url)
    db_job = Job(
        title=job.title,
        description=job.description,
        company=job.company,
        location=job.location,
        status=job.status,
        url=job.url,
        salary_range=job.salary_range,
        notes=job.notes,
        user_id=user_id,
        applied_at=job.applied_at,
    )
    session.add(db_job)
    session.commit()
    session.refresh(db_job)
    return db_job


def read_job_applications_service(user_id, session: Session):
    jobs = session.scalars(select(Job).where(Job.user_id == user_id)).all()
    return jobs


def read_specific_job_application_service(user_id, session: Session, job_id):
    job = session.scalars(
        select(Job).where(Job.user_id == user_id, Job.id == job_id)
    ).first()
    if not job:
        raise JobError(message="Job not found", error_code=404)
    return job


def update_job_application_service(user_id, session: Session, job_id, job_data):
    job = session.scalars(
        select(Job).where(Job.user_id == user_id, Job.id == job_id)
    ).first()
    if not job:
        raise JobError(message="Job not found", error_code=404)
    for key, value in job_data.model_dump(exclude_unset=True).items():
        if key == "url" and value is not None:
            value = str(value)
        setattr(job, key, value)
    session.commit()
    session.refresh(job)
    return job


def delete_job_application_service(user_id, session: Session, job_id):
    job = session.scalars(
        select(Job).where(Job.user_id == user_id, Job.id == job_id)
    ).first()
    if not job:
        raise JobError(message="Job not found", error_code=404)
    session.delete(job)
    session.commit()
