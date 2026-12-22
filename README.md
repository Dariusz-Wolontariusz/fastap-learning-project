# FastAPI Learning

My practice project while working through the official
[FastAPI Tutorial – User Guide](https://fastapi.tiangolo.com/tutorial/).

## What's inside

- `main.py` – a small dance-school API (dancers, classes, login),
  built step by step while learning each tutorial topic
- `jwt_main.py` – the tutorial's OAuth2 + JWT login example

## Topics covered

- Path, query and body parameters, validation
- Pydantic models, nested models, response models
- Status codes and error handling (`HTTPException`)
- Forms and file uploads
- Dependencies (incl. sub-dependencies and `yield`)
- Security: OAuth2 password flow, password hashing, JWT tokens

## Tech

Python 3.13 · FastAPI · Pydantic · uv · PyJWT · pwdlib

## Run it

```bash
uv sync
uv run fastapi dev
```

Then open http://127.0.0.1:8000/docs

## Status

Learning project, work in progress.