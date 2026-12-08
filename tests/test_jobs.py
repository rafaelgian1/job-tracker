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


def test_get_to_same_user_specific_job_returns_200(client, register_and_login_user):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201

    company = test_job["company"]
    title = test_job["title"]
    job_id = response.json().get("id")

    response = client.get(f"/jobs/{job_id}", headers=register_and_login_user)
    assert response.status_code == 200
    assert job_id == response.json().get("id")
    assert company == response.json().get("company")
    assert title == response.json().get("title")


def test_patch_to_same_user_specific_job_returns_200(client, register_and_login_user):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201

    job_id = response.json().get("id")
    updated_company = "a test company"
    response = client.patch(
        f"/jobs/{job_id}",
        headers=register_and_login_user,
        json={"company": updated_company},
    )
    assert response.status_code == 200
    assert response.json().get("company") == updated_company


def test_delete_to_same_user_specific_job_returns_204(client, register_and_login_user):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201

    job_id = response.json().get("id")

    response = client.delete(f"/jobs/{job_id}", headers=register_and_login_user)
    assert response.status_code == 204

    response = client.get(f"/jobs/{job_id}", headers=register_and_login_user)
    assert response.status_code == 404


def test_get_all_jobs_for_user_returns_200(client, register_and_login_user):
    companies = set()
    results = set()
    second_test_job = {"company": "company 2", "title": "title 2"}

    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201
    companies.add(test_job["company"])
    response = client.post(
        "/jobs", headers=register_and_login_user, json=second_test_job
    )
    assert response.status_code == 201
    companies.add(second_test_job["company"])

    response = client.get("/jobs", headers=register_and_login_user)
    assert response.status_code == 200
    assert len(response.json()) == 2
    for result in response.json():
        results.add(result["company"])
    assert results == companies


def test_patch_a_job_with_null_company_returns_422(client, register_and_login_user):
    response = client.post("/jobs", headers=register_and_login_user, json=test_job)
    assert response.status_code == 201
    job_id = response.json().get("id")
    company = response.json().get("company")
    response = client.patch(
        f"/jobs/{job_id}",
        headers=register_and_login_user,
        json={"company": None},
    )
    assert response.status_code == 422
    response = client.get(f"/jobs/{job_id}", headers=register_and_login_user)
    assert response.status_code == 200
    assert response.json().get("company") == company
