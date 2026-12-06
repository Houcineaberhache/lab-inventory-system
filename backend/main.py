"""Laboratory Equipment Inventory - FastAPI application entry point.

Run locally:  uvicorn main:app --reload
On AWS:       Procfile -> uvicorn main:app --host 0.0.0.0 --port 8000
"""
import logging
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

import auth
import config
from database import Base, engine, get_db
from routers import equipment, users

log = logging.getLogger("lab-inventory")

if not config.SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not set (Elastic Beanstalk environment property / .env).")

app = FastAPI(title="Laboratory Equipment Inventory", version="1.0.0")

# Signed session cookie. https_only stays False because the default Beanstalk URL is HTTP.
app.add_middleware(SessionMiddleware, secret_key=config.SECRET_KEY,
                   session_cookie="lab_session", max_age=8 * 3600,
                   same_site="lax", https_only=False)

if config.AUTO_CREATE_TABLES:  # local SQLite dev only
    Base.metadata.create_all(engine)


@app.exception_handler(OperationalError)
async def db_unavailable(request: Request, exc: OperationalError):
    """Database down/unreachable -> clean 503 instead of a stack trace."""
    log.error("Database error: %s", exc.orig)
    return JSONResponse(status_code=503,
                        content={"detail": "Database temporarily unavailable"})


app.include_router(auth.router)
app.include_router(equipment.router)
app.include_router(users.router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}


@app.get("/db-check", tags=["system"])
def db_check(db: Session = Depends(get_db)):
    """Spec 7.7: proves the app can reach Amazon RDS."""
    db.execute(text("SELECT 1"))
    return {"database": "connected"}


# Optional: serve the frontend (Aya) from the same app -> one URL, no CORS needed.
_here = Path(__file__).parent
for _dir in (_here / "static", _here.parent / "frontend"):
    if _dir.is_dir() and any(_dir.glob("*.html")):
        app.mount("/app", StaticFiles(directory=_dir, html=True), name="frontend")

        @app.get("/", include_in_schema=False)
        def root():
            return RedirectResponse("/app/")
        break
