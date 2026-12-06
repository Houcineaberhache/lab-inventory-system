"""Authentication + role-based access (session cookie, Argon2id hashes).

NOTE for Nada (Member 6): this is a working baseline so the whole app runs.
Replace or extend it as the team decides; routes only depend on
get_current_user / require_admin, so swapping the mechanism is a local change.
"""
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import LoginIn, UserOut

# argon2-cffi defaults (m=65536, t=3, p=4) = same params as the seed.sql hashes
ph = PasswordHasher()
_DUMMY_HASH = ph.hash("dummy-password-for-timing")

router = APIRouter(prefix="/api/auth", tags=["auth"])


def hash_password(password: str) -> str:
    return ph.hash(password)


def verify_password(stored_hash: str, password: str) -> bool:
    try:
        return ph.verify(stored_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """401 if not logged in or account disabled. Re-checks the DB each request,
    so deactivating an account takes effect immediately."""
    user_id = request.session.get("user_id")
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        request.session.clear()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")
    return user


@router.post("/login", response_model=UserOut)
def login(data: LoginIn, request: Request, db: Session = Depends(get_db)):
    ident = data.username.strip()
    user = db.scalar(
        select(User).where(or_(User.username == ident, User.email == ident.lower()))
    )
    # Always run one hash verification so timing doesn't reveal if the user exists
    ok = verify_password(user.password_hash if user else _DUMMY_HASH, data.password)
    if not (user and ok and user.is_active):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username or password")
    request.session.clear()
    request.session["user_id"] = user.id
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request):
    request.session.clear()


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
