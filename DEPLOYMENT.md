# Deployment guide

This app ships as four services orchestrated by Docker Compose behind an Nginx
reverse proxy: `db` (PostgreSQL), `redis`, `backend` (FastAPI), `frontend`
(Next.js), and `nginx`.

## 1. Prerequisites

- Docker Engine 24+ and the Docker Compose plugin.
- A host with port 80 available (configurable via `HTTP_PORT`).

## 2. Configure environment

```bash
cp .env.example .env
```

Set strong values for production:

- `SECRET_KEY` — long random string used to sign JWTs. Generate one with
  `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `POSTGRES_PASSWORD` — a strong database password.
- `NEXT_PUBLIC_API_URL` — keep `/api/v1` so the browser talks to the backend
  through Nginx on the same origin. This value is baked into the frontend at
  build time; rebuild the frontend image if you change it.

## 3. Build and run

```bash
docker compose up --build -d
```

- The backend entrypoint waits for Postgres, runs `alembic upgrade head`, then
  starts Uvicorn.
- Visit `http://<host>/` for the app and `http://<host>/docs` for the API.

## 4. Operations

```bash
docker compose ps                 # service status
docker compose logs -f backend    # follow backend logs
docker compose exec backend alembic upgrade head   # manual migration
docker compose down               # stop (keeps the pgdata volume)
docker compose down -v            # stop and delete data
```

## 5. Production hardening checklist

- Terminate TLS at Nginx (add a 443 server block + certificates) or front the
  stack with a managed load balancer / CDN.
- Move Postgres to a managed service and point `DATABASE_URL` at it; drop the
  `db` service from compose.
- Set `ENVIRONMENT=production` and rotate `SECRET_KEY`.
- Configure backups for the `pgdata` volume / managed database.
- Tune Uvicorn workers (e.g. run under Gunicorn with Uvicorn workers) behind
  Nginx for higher throughput.

## 6. Enabling real AI (later phases)

Set `AI_PROVIDER=ollama` (with `OLLAMA_BASE_URL` / `OLLAMA_MODEL`) or
`AI_PROVIDER=openai` (with `OPENAI_API_KEY`). Phase 1 uses the deterministic
`stub` provider, so no external model or key is required.
