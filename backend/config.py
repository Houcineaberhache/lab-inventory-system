"""Configuration read from environment variables (never hard-coded).

Locally: values come from a .env file (git-ignored).
On AWS: they come from Elastic Beanstalk "Environment properties".
"""
import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()  # no-op on AWS (no .env file there)


def get_database_url() -> str:
    """DATABASE_URL wins (used for local SQLite tests); otherwise build the
    PostgreSQL URL from the DB_* variables of the Elastic Beanstalk environment."""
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


SECRET_KEY = os.getenv("SECRET_KEY", "")
# Set AUTO_CREATE_TABLES=1 ONLY for local SQLite dev. On RDS the schema is owned
# by database/schema.sql (Fatima) and the app never creates or drops tables.
AUTO_CREATE_TABLES = os.getenv("AUTO_CREATE_TABLES", "0") == "1"
