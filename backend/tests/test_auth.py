from conftest import login
from database import SessionLocal
from models import User


def test_login_ok_returns_no_password(client):
    r = login(client, "admin", "Admin#12345")
    assert r.status_code == 200
    body = r.json()
    assert body["role"] == "admin" and "password" not in str(body).lower()


def test_login_with_email(client):
    assert login(client, "admin@lab.local", "Admin#12345").status_code == 200


def test_invalid_credentials(client):
    assert login(client, "admin", "wrong").status_code == 401
    assert login(client, "nobody", "whatever").status_code == 401


def test_inactive_account_cannot_login(client):
    assert login(client, "ghost", "Ghost#12345").status_code == 401


def test_protected_routes_need_login(client):
    assert client.get("/api/equipment").status_code == 401
    assert client.get("/api/users").status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_logout(admin):
    assert admin.post("/api/auth/logout").status_code == 204
    assert admin.get("/api/auth/me").status_code == 401


def test_passwords_are_hashed_in_db(client):
    with SessionLocal() as db:
        for u in db.query(User).all():
            assert u.password_hash.startswith("$argon2id$")
