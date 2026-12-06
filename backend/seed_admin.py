"""
seed_admin.py  (OPTIONNEL)
Cree un compte administrateur supplementaire avec un mot de passe que VOUS choisissez.
Le fichier database/seed.sql de Fatima cree deja 'admin' et 'employee' : n'utilisez ce
script que si vous ne connaissez pas leur mot de passe ou si vous voulez votre propre compte.

Usage (depuis le dossier backend/) :
    python seed_admin.py
Le mot de passe est demande au clavier : il n'est ecrit nulle part dans le code ni dans GitHub.
"""
import getpass

from app.database import SessionLocal
from app.models import User
from app.auth.security import hash_password


def main():
    username = input("Nom d'utilisateur admin : ").strip()
    email = input("Email : ").strip()
    password = getpass.getpass("Mot de passe (min. 8 caracteres) : ")

    if not username or "@" not in email or len(password) < 8:
        print("Nom vide, email invalide ou mot de passe trop court.")
        return

    db = SessionLocal()
    try:
        exists = db.query(User).filter((User.username == username) | (User.email == email)).first()
        if exists:
            print("Ce nom d'utilisateur ou cet email existe deja. Rien n'a ete cree.")
            return
        db.add(User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True,
        ))
        db.commit()
        print(f"Admin '{username}' cree avec succes.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
