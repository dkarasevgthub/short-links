import os
import pytest

os.environ.setdefault(
    "DATABASE_URL", "postgresql+asyncpg://shortener:shortener@localhost:5432/shortener")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("KAFKA_BOOTSTRAP_SERVERS", "localhost:9094")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def registered_user(client):
    email = f"user-123@example.com"
    password = "secret123"

    response = client.post(
        "/auth/register", json={"email": email, "password": password})
    assert response.status_code == 201

    return {"email": email, "password": password}


@pytest.fixture()
def auth_token(client, registered_user):
    response = client.post(
        "/auth/login",
        data={"username": registered_user["email"],
              "password": registered_user["password"]},
    )
    assert response.status_code == 200
    return response.json()["access_token"]
