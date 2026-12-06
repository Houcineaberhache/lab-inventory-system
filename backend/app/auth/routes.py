"""
app/auth/routes.py
Endpoints : POST /api/auth/login, POST /api/auth/logout, GET /api/auth/me
"""
import os

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.auth.dependencies import COOKIE_NAME, get_current_user
from app.auth.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Le site de la demo est en HTTP (URL Elastic Beanstalk par defaut) :
# un cookie "Secure" ne serait jamais envoye. Mettre COOKIE_SECURE=true si HTTPS un jour.
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

# Hash factice : on le verifie meme si l'utilisateur n'existe pas,
# pour que la reponse prenne le meme temps (ne revele pas quels noms existent).
_DUMMY_HASH = hash_password("dummy-password-for-timing")


class LoginIn(BaseModel):
    username: str  # nom d'utilisateur OU email
    password: str


@router.post("/login")
def login(data: LoginIn, response: Response, db: Session = Depends(get_db)):
    ident = data.username.strip()
    user = (
        db.query(User)
        .filter(or_(User.username == ident, User.email == ident))
        .first()
    )

    password_ok = verify_password(data.password, user.password_hash if user else _DUMMY_HASH)

    # Meme message pour : utilisateur inconnu, mauvais mot de passe, compte desactive
    if not user or not password_ok or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")

    token = create_access_token(user.id, user.role)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,            # inaccessible au JavaScript (protege du vol par XSS)
        samesite="lax",           # protege contre la plupart des attaques CSRF
        secure=COOKIE_SECURE,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )
    return {"id": user.id, "username": user.username, "role": user.role}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"detail": "Logged out"}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    """Utilise par le frontend pour connaitre le role (afficher/masquer des boutons)."""
    return {"id": user.id, "username": user.username, "role": user.role}
