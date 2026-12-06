"""
app/database.py
Connexion a Amazon RDS (PostgreSQL) via SQLAlchemy.
Les identifiants viennent des variables d'environnement (jamais dans le code).
Variables : DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
NOTE : si Mohammed a deja un fichier equivalent, on gardera le sien et on adaptera les imports.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# URL.create gere correctement les caracteres speciaux dans le mot de passe
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.environ["DB_NAME"],
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Fournit une session par requete FastAPI, puis la ferme."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
