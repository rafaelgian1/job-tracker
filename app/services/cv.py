import pymupdf
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.encryption import encrypt
from app.core.exceptions import CvError
from app.core.timezone_utc import utc_now
from app.models.cv import Cv

max_size_in_bytes = 5 * 1024 * 1024


def upload_cv_service(user_id, session: Session, upload_file: UploadFile):
    if upload_file.file.read(5) != b"%PDF-":
        raise CvError(message="File is not PDF!", error_code=422)
    upload_file.file.seek(0)

    if upload_file.size is None or upload_file.size > max_size_in_bytes:
        raise CvError(
            message="PDF size is either exceeding the limit or its null!",
            error_code=413,
        )
    try:
        with pymupdf.open(stream=upload_file.file.read(), filetype="pdf") as doc:
            raw_text = chr(12).join([page.get_text() for page in doc])
    except pymupdf.FileDataError:
        raise CvError(message="The PDF could not be opened", error_code=422)

    if raw_text.strip() == "":
        raise CvError(message="PDF has no text content!", error_code=422)

    encrypted_text = encrypt(raw_text)
    existing_cv = session.scalars(select(Cv).where(Cv.user_id == user_id)).first()
    if not existing_cv:
        db_cv = Cv(user_id=user_id, raw_text=encrypted_text)
        session.add(db_cv)
        session.commit()
        session.refresh(db_cv)
        return db_cv
    else:
        existing_cv.raw_text = encrypted_text
        existing_cv.extracted_skills = None
        existing_cv.uploaded_at = utc_now()

        session.commit()
        session.refresh(existing_cv)
        return existing_cv
