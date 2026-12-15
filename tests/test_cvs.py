from app.services.cv import max_size_in_bytes


def test_upload_cv_without_token(client, pdf):
    response = client.post(
        "/cv/upload", files={"upload_file": ("cv.pdf", pdf, "application/pdf")}
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_authorized_upload(client, register_and_login_second_test_user, pdf):
    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={"upload_file": ("cv.pdf", pdf, "application/pdf")},
    )
    assert response.status_code == 201


def test_authorized_re_upload(client, register_and_login_second_test_user, pdf):
    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={"upload_file": ("cv.pdf", pdf, "application/pdf")},
    )
    assert response.status_code == 201
    cv_id = response.json().get("id")

    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={"upload_file": ("cv.pdf", pdf, "application/pdf")},
    )
    assert response.status_code == 201
    assert response.json().get("id") == cv_id


def test_upload_file_not_pdf(client, register_and_login_second_test_user):
    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={"upload_file": ("cv.pdf", b"not pdf", "application/pdf")},
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "File is not PDF!"}


def test_upload_file_exceeding_size_limit(client, register_and_login_second_test_user):
    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={
            "upload_file": (
                "cv.pdf",
                b"%PDF-" + b"0" * max_size_in_bytes,
                "application/pdf",
            )
        },
    )
    assert response.status_code == 413
    assert response.json() == {
        "detail": "PDF size is either exceeding the limit or its null!"
    }


def test_upload_pdf_could_not_be_opened(client, register_and_login_second_test_user):
    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={
            "upload_file": (
                "cv.pdf",
                b"%PDF-notPDF",
                "application/pdf",
            )
        },
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "The PDF could not be opened"}


def test_upload_pdf_has_no_text(
    client, register_and_login_second_test_user, pdf_without_text
):
    response = client.post(
        "/cv/upload",
        headers=register_and_login_second_test_user,
        files={"upload_file": ("cv.pdf", pdf_without_text, "application/pdf")},
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "PDF has no text content!"}
