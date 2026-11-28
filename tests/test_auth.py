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


def test_login_user_with_valid_credentials_returns_access_token():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()
    assert response.json().get("token_type") == "bearer"


def test_login_user_with_invalid_credentials_returns_401():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    wrong_password = "wrongpassword"
    response = client.post(
        "/login", data={"username": test_email, "password": wrong_password}
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password!"}


def test_login_user_with_nonexistent_email_returns_401():
    wrong_email = "wrongemail@example.com"
    response = client.post(
        "/login", data={"username": wrong_email, "password": test_password}
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password!"}


def test_logout_user_and_refresh_with_revoked_token_returns_401():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200

    refresh_token = response.json().get("refresh_token")
    response = client.post("/logout", json={"refresh_token": refresh_token})
    assert response.status_code == 204
    response = client.post("/refresh/token", json={"refresh_token": refresh_token})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}


def test_refresh_token_with_valid_refresh_token_returns_new_access_token():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200

    refresh_token = response.json().get("refresh_token")
    response = client.post("/refresh/token", json={"refresh_token": refresh_token})
    assert response.status_code == 200
    access_token = response.json().get("access_token")
    assert access_token is not None
    response = client.get("/jobs", headers={"Authorization": f"Bearer {access_token}"})
    assert response.status_code == 200
    assert response.json() == []


def test_refresh_with_access_token_returns_401():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200

    access_token = response.json().get("access_token")
    response = client.post("/refresh/token", json={"refresh_token": access_token})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token type"}
