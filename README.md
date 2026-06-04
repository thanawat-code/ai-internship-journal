# AI Internship Journal

Turn daily internship notes into an intelligent knowledge base: AI-generated
summaries, skill tracking, weekly/monthly reports, analytics, and a RAG chat
assistant.

> **Status — Phase 1 foundation.** Authentication, journal CRUD, the analytics
> dashboard, and the full Docker stack are implemented and runnable today. The
> AI features are wired behind a provider-agnostic interface using a
> deterministic **stub** provider, so the app works end-to-end without any
> external model. Ollama/OpenAI providers and the remaining AI features land in
> later phases (see [Roadmap](#roadmap)).

## Tech stack

| Layer     | Technology                                                        |
| --------- | ----------------------------------------------------------------- |
| Frontend  | Next.js 15 (App Router), TypeScript, Tailwind, shadcn-style UI, Zustand, React Hook Form + Zod, Recharts |
| Backend   | FastAPI, Python 3.12, SQLAlchemy 2.0, Alembic, Pydantic v2, JWT, slowapi |
| Database  | PostgreSQL                                                        |
| Cache     | Redis                                                             |
| AI layer  | `AIService` interface — stub today; Ollama (Qwen3) / OpenAI next  |
| Infra     | Docker, Docker Compose, Nginx reverse proxy, GitHub Actions CI    |

## Quick start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

Then open:

- App: http://localhost
- API docs (Swagger): http://localhost/docs
- Health: http://localhost/health

Nginx routes `/api`, `/docs`, `/redoc`, `/health` to the backend and everything
else to the Next.js frontend. Database migrations run automatically on backend
startup.

## Local development (without Docker)

**Backend**

```bash
cd backend
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env          # default DATABASE_URL points at Postgres
alembic upgrade head
uvicorn app.main:app --reload # http://localhost:8000/docs
```

**Frontend**

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local
npm run dev                   # http://localhost:3000
```

## Project layout

```
backend/    FastAPI app (clean architecture: routes → services → repositories → models)
frontend/   Next.js 15 App Router application
nginx/      Reverse proxy config
docker-compose.yml
.github/workflows/ci.yml
```

## Tests & quality

```bash
# Backend
cd backend && ruff check app tests && pytest

# Frontend
cd frontend && npm run typecheck && npm run lint && npm run build
```

## Roadmap

- **Phase 1 (this PR):** Auth (JWT + refresh), user profile, journal CRUD with
  search/filter, analytics dashboard, Docker/Nginx, CI. AI enrichment via stub.
- **Phase 2:** Ollama/OpenAI providers — real AI summaries, smart tagging, skill
  extraction.
- **Phase 3:** Weekly/monthly report generation with PDF/DOCX export.
- **Phase 4:** RAG chat assistant (ChromaDB + BGE-M3 embeddings), AI insights,
  Celery background jobs.

See [DEPLOYMENT.md](./DEPLOYMENT.md) for production notes.
