# Backend — FastAPI (Mohammed: equipment/app · Nada: auth/users)

## Structure
```
backend/
  main.py                 app entry point (Procfile -> main:app)
  app/config.py          env vars (.env locally, Beanstalk properties on AWS)
  app/database.py        SQLAlchemy engine (RDS with SSL; SQLite for tests)
  app/models.py          User (Nada) + Equipment (Mohammed), match database/schema.sql
  app/auth/              login/logout/me, JWT cookie, get_current_user, require_admin (Nada)
  app/users/             admin user management (Nada)
  app/equipment/         equipment CRUD, status, stats (Mohammed)
  tests/                 21 tests (pytest, local SQLite)
  dev_main.py            Nada's auth-only test app (do NOT deploy)
```

## Run locally (no AWS needed)
```bash
cd backend
python -m venv venv && venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
pip install -r requirements-dev.txt
copy .env.example .env                               # Linux/Mac: cp
python seed_local.py                                 # prompts for passwords (or set SEED_ADMIN_PASSWORD / SEED_EMPLOYEE_PASSWORD, min 8 chars)
uvicorn main:app --reload --port 8001                # http://127.0.0.1:8001/docs
pytest
```
Local demo logins: `admin` and `employee` (passwords set via `SEED_ADMIN_PASSWORD` / `SEED_EMPLOYEE_PASSWORD` or prompted by `seed_local.py`, min. 8 characters).

## Against RDS
In `.env` remove `DATABASE_URL` and `AUTO_CREATE_TABLES`; set `DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD SECRET_KEY`
(`SECRET_KEY` >= 32 chars). Your public IP must be allowed in the RDS security group. Check `/db-check`.

## Endpoints
| Method | Route | Who |
| --- | --- | --- |
| POST | `/api/auth/login` `{username|email, password}` -> sets HttpOnly cookie | public |
| POST | `/api/auth/logout`, GET `/api/auth/me` | logged in |
| GET | `/api/equipment` (`?q=&category=&status=&limit=&offset=`), `/stats`, `/categories`, `/{id}` | logged in |
| PATCH | `/api/equipment/{id}/status` | admin + employee |
| POST / PUT / DELETE | `/api/equipment[/{id}]` | admin |
| GET / POST | `/api/users` | admin |
| PATCH | `/api/users/{id}/deactivate` and `/activate` | admin |
| GET | `/health`, `/db-check` | public |

Frontend: put HTML in `frontend/` -> served at `/app/` (same origin as the API, so the cookie works). Use relative URLs `/api/...`.

## Deploy (Elastic Beanstalk)
Zip the **contents** of `backend/` (`main.py`, `Procfile`, `requirements.txt`, `app/` at the zip root; exclude `tests/`, `venv/`, `.env`, `dev_main.py`).
Env properties: `DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD SECRET_KEY` (never `COOKIE_SECURE=true` on plain HTTP).
The app never creates tables on RDS: `database/schema.sql` + `seed.sql` own the schema.
