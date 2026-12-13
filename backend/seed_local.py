"""Fill a LOCAL SQLite database with demo data (admin / employee + 5 equipment).

Usage (from backend/, with .env pointing to SQLite):   python seed_local.py
Refuses to run against PostgreSQL/RDS (there: database/seed.sql or seed_admin.py).
"""
import getpass
import os

from app.auth.security import hash_password
from app.config import get_database_url
from app.database import Base, SessionLocal, engine
from app.models import Equipment, User

assert get_database_url().startswith("sqlite"), "seed_local.py is for local SQLite only"


def _get_password(env_var: str, label: str) -> str:
    password = os.getenv(env_var) or getpass.getpass(f"{label} password (min. 8 chars): ")
    if len(password) < 8:
        raise SystemExit(f"{label} password must be at least 8 characters.")
    return password


Base.metadata.create_all(engine)
with SessionLocal() as db:
    if db.query(User).count() == 0:
        admin_password = _get_password("SEED_ADMIN_PASSWORD", "Admin")
        employee_password = _get_password("SEED_EMPLOYEE_PASSWORD", "Employee")
        db.add_all([
            User(username="admin", email="admin@lab.local",
                 password_hash=hash_password(admin_password), role="admin"),
            User(username="employee", email="employee@lab.local",
                 password_hash=hash_password(employee_password), role="employee"),
        ])
    if db.query(Equipment).count() == 0:
        db.add_all([
            Equipment(name="Dell OptiPlex", category="Computer", serial_number="PC001", location="Lab A"),
            Equipment(name="HP Monitor", category="Monitor", serial_number="MON001", status="In Use", location="Lab A"),
            Equipment(name="Epson Projector", category="Projector", serial_number="PROJ001", status="Under Maintenance", location="Lab B"),
            Equipment(name="HP Printer", category="Printer", serial_number="PR001", status="Out of Service", location="Lab B"),
            Equipment(name="Dell Latitude", category="Computer", serial_number="PC002", location="Lab A"),
        ])
    db.commit()
print("Local demo data ready. Users: admin and employee.")
