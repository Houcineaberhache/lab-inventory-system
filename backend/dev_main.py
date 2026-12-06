"""
dev_main.py  --  FICHIER DE TEST LOCAL UNIQUEMENT (a la racine du projet).
Il permet de tester l'authentification sans attendre le main.py de Mohammed.
Quand son main.py existera, il suffira d'y ajouter ces deux lignes :
    from app.auth.routes import router as auth_router
    from app.users.routes import router as users_router
    app.include_router(auth_router); app.include_router(users_router)
Ne pas deployer ce fichier (le Procfile pointe vers main:app).

Lancer :  uvicorn dev_main:app --reload
Docs interactives :  http://127.0.0.1:8000/docs
"""
from fastapi import Depends, FastAPI

from app.auth.dependencies import get_current_user, require_admin
from app.auth.routes import router as auth_router
from app.users.routes import router as users_router

app = FastAPI(title="Auth - test local")
app.include_router(auth_router)
app.include_router(users_router)


# Deux routes bidon pour verifier les permissions
@app.get("/api/test/any-user")
def any_user(user=Depends(get_current_user)):
    return {"ok": True, "user": user.username}


@app.delete("/api/test/admin-only")
def admin_only(user=Depends(require_admin)):
    return {"ok": True, "admin": user.username}
