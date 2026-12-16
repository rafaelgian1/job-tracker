import pytest
import redis
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.auth import token_store
from app.core.config import settings
from app.core.database import Base, get_session
from main import app
import pymupdf

test_db_url = f"postgresql+psycopg://{settings.postgres_user}:{settings.postgres_password}@{settings.postgres_host}:{settings.postgres_port}/{'job_tracker_test'}"
test_engine = create_engine(test_db_url, echo=True)
r_test = redis.Redis.from_url("redis://localhost:6379/1", decode_responses=True)


@pytest.fixture(autouse=True)
def create_tables_in_test_db():
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)


# Used by fastapi to replace get_session during requests with dependency_overrides
def get_test_session():
    with Session(test_engine) as session:
        yield session


@pytest.fixture(autouse=True)
def while_running_tests_write_to_redis_test(monkeypatch):
    monkeypatch.setattr(token_store, "r", r_test)
    yield
    r_test.flushdb()


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def register_and_login_user(client):
    test_email = "test@example.com"
    test_password = "password12345"
    response = client.post(
        "/register/", json={"email": test_email, "password": test_password}
    )
    assert response.status_code == 201
    response = client.post(
        "/login", data={"username": test_email, "password": test_password}
    )
    assert response.status_code == 200
    access_token = response.json().get("access_token")
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def register_and_login_second_test_user(client):
    test_second_user_email = "test1@example.com"
    test_second_user_password = "password12345"
    response_second_user = client.post(
        "/register/",
        json={"email": test_second_user_email, "password": test_second_user_password},
    )
    assert response_second_user.status_code == 201

    response_second_user = client.post(
        "/login",
        data={
            "username": test_second_user_email,
            "password": test_second_user_password,
        },
    )
    assert response_second_user.status_code == 200
    access_token = response_second_user.json().get("access_token")
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def pdf():
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "test")
        return doc.tobytes()


@pytest.fixture
def pdf_without_text():
    with pymupdf.open() as doc:
        doc.new_page()
        return doc.tobytes()


# Used by tests to let them read the database directly
@pytest.fixture
def open_session():
    with Session(test_engine) as session:
        yield session


app.dependency_overrides[get_session] = get_test_session
