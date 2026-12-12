import os
import sys
import tempfile
from pathlib import Path

# Must be set BEFORE importing the app (local SQLite, never the real RDS)
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["SECRET_KEY"] = "test-secret-key-test-secret-key-0123456789"
os.environ["AUTO_CREATE_TABLES"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from app.auth.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Equipment, User
from main import app


@pytest.fixture()
def db_seed():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        db.add_all([
            User(username="admin", email="admin@lab.local",
                 password_hash=hash_password("Admin#12345"), role="admin"),
            User(username="employee", email="employee@lab.local",
                 password_hash=hash_password("Employee#123"), role="employee"),
            User(username="ghost", email="ghost@lab.local",
                 password_hash=hash_password("Ghost#12345"), role="employee", is_active=False),
            Equipment(name="Dell OptiPlex", category="Computer", serial_number="PC001"),
            Equipment(name="HP Monitor", category="Monitor", serial_number="MON001", status="In Use"),
        ])
        db.commit()


@pytest.fixture()
def client(db_seed):
    return TestClient(app)


def login(client, username, password):
    return client.post("/api/auth/login", json={"username": username, "password": password})


@pytest.fixture()
def admin(client):
    assert login(client, "admin", "Admin#12345").status_code == 200
    return client


@pytest.fixture()
def employee(client):
    assert login(client, "employee", "Employee#123").status_code == 200
    return client
