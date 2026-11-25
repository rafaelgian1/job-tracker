from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.jwt_bearer import get_current_user_id
from app.core.database import get_session
from app.schemas.job import JobCreate, JobPatch, JobResponse
from app.services.jobs import (
    create_job_service,
    delete_job_application_service,
    read_job_applications_service,
    read_specific_job_application_service,
    update_job_application_service,
)

router = APIRouter()


@router.post("/jobs", response_model=JobResponse, status_code=201)
def create_job(
    user_id: Annotated[int, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)],
    job: JobCreate,
):
    create_job_result = create_job_service(user_id, session, job)
    return create_job_result


@router.get("/jobs", response_model=list[JobResponse], status_code=200)
def read_job_applications(
    user_id: Annotated[int, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)],
):
    read_job_applications_result = read_job_applications_service(user_id, session)
    return read_job_applications_result


@router.get("/jobs/{job_id}", response_model=JobResponse, status_code=200)
def read_specific_job_application(
    user_id: Annotated[int, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)],
    job_id: int,
):
    read_specific_job_application_result = read_specific_job_application_service(
        user_id, session, job_id
    )
    return read_specific_job_application_result


@router.patch("/jobs/{job_id}", response_model=JobResponse, status_code=200)
def update_job_application(
    user_id: Annotated[int, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)],
    job_id: int,
    job: JobPatch,
):
    update_job_application_result = update_job_application_service(
        user_id, session, job_id, job
    )
    return update_job_application_result


@router.delete("/jobs/{job_id}", status_code=204)
def delete_job_application(
    user_id: Annotated[int, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)],
    job_id: int,
):
    delete_job_application_service(user_id, session, job_id)
