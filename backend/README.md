# AI Internship Journal — Backend

FastAPI + SQLAlchemy + Alembic backend for the AI Internship Journal.

## Architecture

```
app/
  api/          FastAPI routers + dependency injection
  ai/           Provider-agnostic AI interface (stub in Phase 1)
  core/         Config, security (JWT/bcrypt), rate limiter, exceptions
  db/           Engine + session + declarative base
  models/       SQLAlchemy ORM models
  repositories/ Data-access layer (Repository pattern)
  schemas/      Pydantic request/response models
  services/     Business logic (Service layer)
alembic/        Database migrations
tests/          Pytest suite (SQLite, isolated per test)
```

Clean layering: routes → services → repositories → models. The AI layer is
behind an `AIService` interface so Ollama/OpenAI providers can be added without
touching the rest of the app.

## Local development

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env            # adjust DATABASE_URL for local Postgres/SQLite
alembic upgrade head
uvicorn app.main:app --reload
```

Swagger UI: http://localhost:8000/docs

## Tests & lint

```bash
pytest
ruff check app tests
```

## Migrations

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```
