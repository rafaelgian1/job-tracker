import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import Base, get_session
from main import app

test_db_url = f"postgresql+psycopg://{settings.postgres_user}:{settings.postgres_password}@{settings.postgres_host}:{settings.postgres_port}/{'job_tracker_test'}"
test_engine = create_engine(test_db_url, echo=True)


@pytest.fixture(autouse=True, scope="session")
def create_tables_in_test_db():
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)

def get_test_session():
    with Session(test_engine) as session:
        yield session
        
app.dependency_overrides[get_session] = get_test_session