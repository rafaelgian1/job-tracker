from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_list_jobs_without_token_returns_401():
    response = client.get("/jobs")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
