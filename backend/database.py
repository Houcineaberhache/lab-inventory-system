import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import get_database_url


class Base(DeclarativeBase):
    pass


_url = get_database_url()
_kwargs = {"pool_pre_ping": True, "pool_recycle": 300}

if _url.startswith("sqlite"):
    _kwargs["connect_args"] = {"check_same_thread": False}
else:
    # RDS requires SSL. Local Docker Postgres: set DB_SSLMODE=disable.
    _kwargs["connect_args"] = {
        "sslmode": os.getenv("DB_SSLMODE", "require"),
        "keepalives": 1,
        "keepalives_idle": 30,
        "keepalives_interval": 10,
        "keepalives_count": 5,
    }

engine = create_engine(_url, **_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()