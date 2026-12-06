# Backend — FastAPI (Member 3: Mohammed)

## Run locally (no AWS needed)
```bash
cd backend
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                                 # Windows: copy .env.example .env
python seed_local.py                                 # demo data in local SQLite
uvicorn main:app --reload                            # http://127.0.0.1:8000/docs
pytest                                               # 20 tests
```
Demo logins (local only): `admin / Admin#12345`, `employee / Employee#123`.

## Endpoints
| Method | Route | Who |
| --- | --- | --- |
| POST | `/api/auth/login`, `/api/auth/logout` | public / any |
| GET | `/api/auth/me` | logged in |
| GET | `/api/equipment` (`?q=&category=&status=&limit=&offset=`) | logged in |
| GET | `/api/equipment/stats`, `/categories`, `/{id}` | logged in |
| PATCH | `/api/equipment/{id}/status` | admin + employee |
| POST / PUT / DELETE | `/api/equipment[/{id}]` | admin |
| GET / POST / PATCH | `/api/users[/{id}]` | admin |
| GET | `/health`, `/db-check` | public (db-check = RDS test) |

## Deploy to Elastic Beanstalk
Zip the **contents** of `backend/` (`main.py`, `requirements.txt`, `Procfile` at the zip root; exclude `tests/`, `.env`, `venv/`).
Env properties: `DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD SECRET_KEY`.
The app never creates tables on RDS: run `database/schema.sql` then `seed.sql` first.
