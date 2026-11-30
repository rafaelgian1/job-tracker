from fastapi.testclient import TestClient

from app.core.config import settings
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


def test_users_me_with_valid_access_token_returns_200():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200
    access_token = response.json().get("access_token")
    response = client.get(
        "/users/me", headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200
    assert "hashed_password" not in response.json()
    assert response.json().get("email") == test_email


def test_users_me_with_invalid_access_token_returns_401():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200
    access_token = response.json().get("access_token")
    invalid_access_token = access_token + "invalid"
    response = client.get(
        "/users/me", headers={"Authorization": f"Bearer {invalid_access_token}"}
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "Could not validate credentials"}


def test_users_me_with_refresh_token_returns_401():
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200
    refresh_token = response.json().get("refresh_token")
    response = client.get(
        "/users/me", headers={"Authorization": f"Bearer {refresh_token}"}
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid Token Type"}


def test_users_me_with_expired_access_token_returns_401(monkeypatch):
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201
    monkeypatch.setattr(settings, "access_token_expire_minutes", -1)

    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200
    access_token = response.json().get("access_token")
    response = client.get(
        "/users/me", headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "Could not validate credentials"}


def test_logout_second_time_with_same_refresh_token_returns_401():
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
    response = client.post("/logout", json={"refresh_token": refresh_token})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}


def test_register_with_password_too_short_returns_422():
    short_password = "short"
    response = client.post(
        "/register/", json={"email": test_email, "password": short_password}
    )
    assert response.status_code == 422
    response_json = response.json().get("detail")[0]
    assert response_json.get("loc") == ["body", "password"]
    assert (
        response_json.get("msg")
        == "Value error, Password must be between 8 and 72 bytes in length when encoded in UTF-8."
    )
