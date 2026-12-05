test_job = {"title": "test job", "company": "test company"}


def test_list_jobs_without_token_returns_401(client):
    response = client.get("/jobs")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_list_for_a_login_user_returns_empty_list(client, register_and_login_user):
    response = client.get("/jobs", headers=register_and_login_user)
    assert response.status_code == 200
    assert response.json() == []


def test_create_a_job_for_a_login_user_returns_201(client, register_and_login_user):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201
    assert response.json()


def test_get_access_as_a_different_user_returns_404(
    client, register_and_login_user, register_and_login_second_test_user
):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201
    job_id = response.json().get("id")

    get_job_of_other_user = client.get(
        f"/jobs/{job_id}", headers=register_and_login_second_test_user
    )
    assert get_job_of_other_user.status_code == 404
    assert get_job_of_other_user.json() == {"detail": "Job not found"}


def test_patch_access_as_a_different_user_returns_404(
    client, register_and_login_user, register_and_login_second_test_user
):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201
    job_id = response.json().get("id")
    company = response.json().get("company")

    patch_job_of_other_user = client.patch(
        f"/jobs/{job_id}",
        headers=register_and_login_second_test_user,
        json={"company": "second company"},
    )
    assert patch_job_of_other_user.status_code == 404
    assert patch_job_of_other_user.json() == {"detail": "Job not found"}

    response = client.get(f"/jobs/{job_id}", headers=register_and_login_user)
    assert response.status_code == 200
    assert response.json().get("company") == company


def test_delete_access_as_a_different_user_returns_404(
    client, register_and_login_user, register_and_login_second_test_user
):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201

    job_id = response.json().get("id")

    delete_job_of_other_user = client.delete(
        f"/jobs/{job_id}", headers=register_and_login_second_test_user
    )
    assert delete_job_of_other_user.status_code == 404
    assert delete_job_of_other_user.json() == {"detail": "Job not found"}

    response = client.get(f"/jobs/{job_id}", headers=register_and_login_user)
    assert response.status_code == 200
    assert response.json().get("id") == job_id
