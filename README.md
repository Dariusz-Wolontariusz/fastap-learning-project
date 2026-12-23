# FastAPI Learning

My practice project while working through the official
[FastAPI Tutorial – User Guide](https://fastapi.tiangolo.com/tutorial/).

## What's inside

- `main.py` – a small dance-school API (dancers, classes), built step by step while learning each tutorial topic
- `login.py` – authentication: login (`POST /token`), JWT tokens, current user (`APIRouter`)
- `db.py` – in-memory data (dancers)
- `schemas.py` – Pydantic models          ←
- `config.py` – settings loaded from `.env`   ←

## Topics covered

- Path, query and body parameters, validation
- Pydantic models, nested models, response models
- Status codes and error handling (`HTTPException`)
- Forms and file uploads
- Dependencies (incl. sub-dependencies and `yield`)
- **Security:** OAuth2 password flow, JWT access tokens (PyJWT, HS256, 30-min expiry), Argon2 password hashing (pwdlib)
- Multiple files with `APIRouter`
- Settings and secrets from `.env` (pydantic-settings)

## Tech

Python 3.13 · FastAPI · Pydantic · pydantic-settings · uv · PyJWT · pwdlib

## Run it

```bash
uv sync
echo "SECRET_KEY=$(openssl rand -hex 32)" > .env
uv run fastapi dev
```

Then open http://127.0.0.1:8000/docs → 🔒 Authorize → log in → call `GET /dancers/me`.

## Status

Learning project, work in progress.