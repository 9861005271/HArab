import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.auth import hash_password
from app.models import User, UserRole

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def admin_token(client):
    db = TestingSessionLocal()
    admin = User(
        name="Admin",
        email="admin@test.gov",
        password_hash=hash_password("Admin123!"),
        role=UserRole.admin,
    )
    db.add(admin)
    db.commit()
    db.close()

    resp = client.post("/auth/login", json={"email": "admin@test.gov", "password": "Admin123!"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def specialist_token(client, admin_token):
    create_resp = client.post(
        "/auth/register",
        json={
            "name": "Specialist",
            "email": "specialist@test.gov",
            "password": "Spec123!",
            "role": "specialist",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert create_resp.status_code == 200

    resp = client.post("/auth/login", json={"email": "specialist@test.gov", "password": "Spec123!"})
    assert resp.status_code == 200
    return resp.json()["access_token"]
