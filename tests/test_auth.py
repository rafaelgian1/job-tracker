from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
test_email = "test@example.com"
test_password = "password12345"


def test_register_user_with_valid_response_data():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201
    assert response.json().get("email") == test_email
    assert "hashed_password" not in response.json()

def test_register_user_with_already_registered_email_returns_409():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}