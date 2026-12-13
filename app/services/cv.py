import pymupdf
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.exceptions import CvError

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
