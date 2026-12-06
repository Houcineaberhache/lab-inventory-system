"""
app/auth/dependencies.py
Les "gardiens" a mettre sur les routes de FastAPI :
    Depends(get_current_user)  -> il faut etre connecte
    Depends(require_admin)     -> il faut etre connecte ET admin
Mohammed les utilise sur les routes du materiel.
"""
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.auth.security import decode_access_token

COOKIE_NAME = "access_token"


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Lit le cookie, verifie le token, recharge l'utilisateur depuis la base."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")

    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")

    user = db.get(User, int(payload["sub"]))
    # On relit la base a chaque requete : un compte desactive est bloque immediatement,
    # meme si son token n'a pas encore expire.
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Account not available")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """401 si non connecte (via get_current_user), 403 si connecte mais pas admin."""
    if user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")
    return user
