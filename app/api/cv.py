from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.orm import Session

from app.auth.jwt_bearer import get_current_user_id
from app.core.database import get_session
from app.schemas.cv import CVResponse
from app.services.cv import upload_cv_service

router = APIRouter()


@router.post("/cv/upload", response_model=CVResponse, status_code=201)
def upload_cv(
    user_id: Annotated[int, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)],
    upload_file: UploadFile,
):
    upload_cv_result = upload_cv_service(user_id, session, upload_file)
    return upload_cv_result
