from app.database import SessionLocal
from app.models import User
from conftest import login


def test_login_ok_returns_role_and_no_password(client):
    r = login(client, "admin", "Admin#12345")
    assert r.status_code == 200
    body = r.json()
    assert body["role"] == "admin" and "password" not in str(body).lower()
    assert "access_token" in r.cookies or "access_token" in client.cookies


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


def test_me_and_logout(admin):
    assert admin.get("/api/auth/me").json()["username"] == "admin"
    assert admin.post("/api/auth/logout").status_code == 200
    assert admin.get("/api/auth/me").status_code == 401


def test_tampered_token_rejected(client):
    client.cookies.set("access_token", "not.a.jwt")
    assert client.get("/api/equipment").status_code == 401


def test_passwords_are_hashed_in_db(client):
    with SessionLocal() as db:
        for u in db.query(User).all():
            assert u.password_hash.startswith("$argon2id$")
