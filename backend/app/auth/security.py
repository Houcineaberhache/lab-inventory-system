"""
app/auth/security.py
Briques de securite : hachage des mots de passe (argon2) et tokens JWT.
Aucune dependance vers la base de donnees ni vers le reste du projet :
ce fichier peut donc etre copie tel quel dans le depot de l'equipe.
"""
import os
from datetime import datetime, timedelta, timezone

import jwt  # PyJWT
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError

# ---------------------------------------------------------------
# 1) Configuration (lue dans les variables d'environnement)
# ---------------------------------------------------------------
# SECRET_KEY : cle secrete qui signe les tokens.
# En production, elle vient des "environment properties" de Elastic Beanstalk.
# Pas de valeur par defaut : si elle manque, l'application doit refuser de demarrer.
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# ---------------------------------------------------------------
# 2) Hachage des mots de passe
# ---------------------------------------------------------------
_hasher = PasswordHasher()  # parametres par defaut surs (argon2id)


def hash_password(password: str) -> str:
    """Transforme un mot de passe en hash. C'est CE hash qu'on stocke dans PasswordHash."""
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Compare un mot de passe saisi avec le hash stocke. Renvoie True/False."""
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


# ---------------------------------------------------------------
# 3) Tokens JWT
# ---------------------------------------------------------------
def create_access_token(user_id: int, role: str) -> str:
    """Cree un token signe contenant l'id, le role et une date d'expiration."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "role": role, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Verifie la signature et l'expiration. Renvoie le contenu, ou None si invalide."""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:  # token falsifie, expire, mal forme...
        return None
