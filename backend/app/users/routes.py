"""
app/users/routes.py
Gestion des comptes, reservee aux administrateurs :
    POST  /api/users                    creer un compte
    GET   /api/users                    lister les comptes
    PATCH /api/users/{id}/deactivate    desactiver un compte
    PATCH /api/users/{id}/activate      reactiver un compte
"""
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.auth.dependencies import require_admin
from app.auth.security import hash_password

# Toutes les routes de ce fichier exigent le role admin
router = APIRouter(
    prefix="/api/users",
    tags=["users"],
    dependencies=[Depends(require_admin)],
)


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    # Obligatoire : la colonne users.email est NOT NULL dans le schema de Fatima
    email: str = Field(max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)
    role: Literal["admin", "employee"] = "employee"


class UserOut(BaseModel):
    """Ce qu'on renvoie : JAMAIS le hash du mot de passe."""
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    user = User(
        username=data.username.strip(),
        email=data.email.strip(),
        password_hash=hash_password(data.password),
        role=data.role,
        is_active=True,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # username ou email deja pris (contraintes UNIQUE)
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Username or email already exists")
    db.refresh(user)
    return user


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).order_by(User.id).all()


def _set_active(user_id: int, value: bool, db: Session, current: User) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if not value and user.id == current.id:
        # Evite qu'un admin se bloque lui-meme
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You cannot deactivate your own account")
    user.is_active = value
    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}/deactivate", response_model=UserOut)
def deactivate_user(user_id: int, db: Session = Depends(get_db), current: User = Depends(require_admin)):
    return _set_active(user_id, False, db, current)


@router.patch("/{user_id}/activate", response_model=UserOut)
def activate_user(user_id: int, db: Session = Depends(get_db), current: User = Depends(require_admin)):
    return _set_active(user_id, True, db, current)
