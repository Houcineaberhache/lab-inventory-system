"""
app/database.py
SQLAlchemy connection (Amazon RDS PostgreSQL in production, SQLite for local tests).
RDS requires SSL: sslmode=require by default. Local Docker Postgres: DB_SSLMODE=disable.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_database_url


class Base(DeclarativeBase):
    pass


DATABASE_URL = get_database_url()
_kwargs = {"pool_pre_ping": True, "pool_recycle": 300}  # survive idle RDS connections

if DATABASE_URL.startswith("sqlite"):
    _kwargs["connect_args"] = {"check_same_thread": False}
else:
    _kwargs["connect_args"] = {
        "sslmode": os.getenv("DB_SSLMODE", "require"),
        "keepalives": 1,
        "keepalives_idle": 30,
        "keepalives_interval": 10,
        "keepalives_count": 5,
    }

engine = create_engine(DATABASE_URL, **_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    """One DB session per FastAPI request, always closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
