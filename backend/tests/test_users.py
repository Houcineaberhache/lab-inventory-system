from fastapi.testclient import TestClient

from main import app
from conftest import login

NEW = {"username": "sara", "email": "sara@lab.local", "password": "Sara#12345", "role": "employee"}


def test_employee_cannot_manage_users(employee):
    assert employee.get("/api/users").status_code == 403
    assert employee.post("/api/users", json=NEW).status_code == 403


def test_admin_creates_user_who_can_login(admin, client):
    r = admin.post("/api/users", json=NEW)
    assert r.status_code == 201 and "password" not in str(r.json()).lower()
    assert len(admin.get("/api/users").json()) == 4
    admin.post("/api/auth/logout")
    assert login(client, "sara", "Sara#12345").status_code == 200


def test_duplicate_user_and_weak_password(admin):
    admin.post("/api/users", json=NEW)
    assert admin.post("/api/users", json=NEW).status_code == 409
    assert admin.post("/api/users", json={**NEW, "username": "x2", "password": "short"}).status_code == 422


def test_deactivate_locks_user_out_immediately(admin):
    uid = next(u["id"] for u in admin.get("/api/users").json() if u["username"] == "employee")
    other = TestClient(app)
    assert login(other, "employee", "Employee#123").status_code == 200
    assert admin.patch(f"/api/users/{uid}/deactivate").status_code == 200
    assert other.get("/api/equipment").status_code == 401
    assert admin.patch(f"/api/users/{uid}/activate").status_code == 200
    assert other.get("/api/equipment").status_code == 200


def test_admin_cannot_deactivate_self(admin):
    me = admin.get("/api/auth/me").json()["id"]
    assert admin.patch(f"/api/users/{me}/deactivate").status_code == 400
