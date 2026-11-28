from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_register_user_with_valid_response_data():
    test_email = "test@example.com"
    test_password = "password12345"

    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201
    assert response.json().get("email") == test_email
    assert "hashed_password" not in response.json()
