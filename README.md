# Sky Takeout

REST API backend for a food delivery platform built with FastAPI, SQLAlchemy, and PostgreSQL.

## Stack

- FastAPI + uvicorn
- SQLAlchemy
- PostgreSQL
- JWT auth via `python-jose`
- bcrypt password hashing via `passlib`
- Docker Compose for local DB

## Run Locally

```bash
docker compose up -d db
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

Default admin: `admin` / `123456`

## Modules

- Employee login (JWT) and CRUD
- Category CRUD
- Dish CRUD with flavor variants
- Shopping cart (add / sub / clear)
- Order submission and history
- Shop status toggle
- User-side dish and category browsing

## Notes

- User endpoints use `X-User-Id` header in place of WeChat OAuth.
- Tables are auto-created on startup. Use Alembic for production migrations.
