"""Pytest fixtures: isolated SQLite DB and authenticated client."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Import models so metadata is populated before create_all.
import app.models  # noqa: F401
from app.core.limiter import limiter
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app

# Rate limiting is exercised separately; disable it for functional tests so the
# shared in-memory bucket does not bleed across test cases.
limiter.enabled = False


@pytest.fixture
def db_session() -> Generator:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as c:
        yield c
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def sample_user() -> dict:
    return {
        "name": "Ada Intern",
        "email": "ada@example.com",
        "password": "supersecret123",
        "university": "MIT",
        "company": "Acme Corp",
        "position": "SWE Intern",
    }


@pytest.fixture
def auth_client(client: TestClient, sample_user: dict) -> TestClient:
    resp = client.post("/api/v1/auth/register", json=sample_user)
    assert resp.status_code == 201, resp.text
    token = resp.json()["tokens"]["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client
