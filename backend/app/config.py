"""Configuration read from environment variables (never hard-coded).

Locally: values come from backend/.env (git-ignored).
On AWS: they come from Elastic Beanstalk "Environment properties".
"""
import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()  # no-op on AWS (no .env file there)


def get_database_url() -> str:
    """DATABASE_URL wins (local SQLite tests); otherwise build the PostgreSQL
    URL from the DB_* variables set on Elastic Beanstalk."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    host = os.getenv("DB_HOST")
    if not host:
        raise RuntimeError(
            "Database not configured: set DB_HOST, DB_PORT, DB_NAME, DB_USER, "
            "DB_PASSWORD (or DATABASE_URL for local tests)."
        )
    user = quote_plus(os.getenv("DB_USER", ""))
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "laboratoryinventory")
    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"


# Set AUTO_CREATE_TABLES=1 ONLY for local SQLite dev. On RDS the schema is owned
# by database/schema.sql (Fatima): the app never creates or drops tables there.
AUTO_CREATE_TABLES = os.getenv("AUTO_CREATE_TABLES", "0") == "1"
