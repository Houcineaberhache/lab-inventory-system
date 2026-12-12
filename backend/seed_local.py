"""Fill a LOCAL SQLite database with demo data (admin / employee + 5 equipment).

Usage (from backend/, with .env pointing to SQLite):   python seed_local.py
Refuses to run against PostgreSQL/RDS (there: database/seed.sql or seed_admin.py).
"""
from app.auth.security import hash_password
from app.config import get_database_url
from app.database import Base, SessionLocal, engine
from app.models import Equipment, User

assert get_database_url().startswith("sqlite"), "seed_local.py is for local SQLite only"

Base.metadata.create_all(engine)
with SessionLocal() as db:
    if db.query(User).count() == 0:
        db.add_all([
            User(username="admin", email="admin@lab.local",
                 password_hash=hash_password("Admin#12345"), role="admin"),
            User(username="employee", email="employee@lab.local",
                 password_hash=hash_password("Employee#123"), role="employee"),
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
print("Local demo data ready. Logins: admin / Admin#12345  and  employee / Employee#123")
