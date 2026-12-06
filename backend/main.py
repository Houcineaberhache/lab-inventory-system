"""Laboratory Equipment Inventory - FastAPI application entry point.

Run locally:  uvicorn main:app --reload --port 8001
On AWS:       Procfile -> uvicorn main:app --host 0.0.0.0 --port 8000
"""
import logging
import os
from pathlib import Path

import app.config as config  # also loads backend/.env (see app/__init__.py)
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.auth.routes import router as auth_router
from app.database import Base, engine, get_db
from app.equipment.routes import router as equipment_router
from app.users.routes import router as users_router

log = logging.getLogger("lab-inventory")

if len(os.environ.get("SECRET_KEY", "")) < 32:
    raise RuntimeError("SECRET_KEY must be set and at least 32 characters long.")

app = FastAPI(title="Laboratory Equipment Inventory", version="1.0.0")

if config.AUTO_CREATE_TABLES:  # local SQLite dev only, never on RDS
    Base.metadata.create_all(engine)


@app.exception_handler(OperationalError)
async def db_unavailable(request: Request, exc: OperationalError):
    """Database down/unreachable -> clean 503 instead of a stack trace."""
    log.error("Database error: %s", exc.orig)
    return JSONResponse(status_code=503, content={"detail": "Database temporarily unavailable"})


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(equipment_router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}


@app.get("/db-check", tags=["system"])
def db_check(db: Session = Depends(get_db)):
    """Spec 7.7: proves the app can reach Amazon RDS."""
    db.execute(text("SELECT 1"))
    return {"database": "connected"}


# Serve the frontend (Aya) from the same app: one address -> the auth cookie just works.
_here = Path(__file__).parent
for _dir in (_here / "static", _here.parent / "frontend"):
    if _dir.is_dir() and any(_dir.glob("*.html")):
        app.mount("/app", StaticFiles(directory=_dir, html=True), name="frontend")

        @app.get("/", include_in_schema=False)
        def root():
            return RedirectResponse("/app/")
        break
