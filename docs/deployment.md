# Deployment Guide

## Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Services:

- `postgres`: PostgreSQL 16, database `dongshan_os`.
- `redis`: Redis 7.
- `backend`: FastAPI on container port `8000`, mapped to host `18000` by default.
- `frontend`: Next.js on container port `3000`, mapped to host `13000` by default.

The default image variables use Public ECR mirrors of Docker Official Images to reduce Docker Hub pull failures. If your network prefers Docker Hub, set `PYTHON_IMAGE=python:3.12-slim`, `NODE_IMAGE=node:20-alpine`, `POSTGRES_IMAGE=postgres:16-alpine` and `REDIS_IMAGE=redis:7-alpine`.

## Environment Variables

Required:

- `DATABASE_URL`
- `REDIS_URL`
- `NEXT_PUBLIC_API_BASE_URL`
- `BACKEND_PORT`
- `FRONTEND_PORT`

Optional AI variables:

- `AI_PROVIDER`: `openai`, `claude` or `gemini`.
- `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL`.
- `CLAUDE_BASE_URL`, `CLAUDE_API_KEY`, `CLAUDE_MODEL`.
- `GEMINI_BASE_URL`, `GEMINI_API_KEY`, `GEMINI_MODEL`.

## Production Notes

- Replace `.env.example` with a real `.env` file and never commit secrets.
- Put the FastAPI service behind a reverse proxy such as Nginx, Caddy or a cloud load balancer.
- Restrict `BACKEND_CORS_ORIGINS` to the production frontend domain.
- Use a managed PostgreSQL instance for durability.
- Enable Redis persistence or use managed Redis if reminders and cached aggregation data become critical.
- Add a scheduled job for official-news aggregation if the platform moves from demo to production.

## Health Checks

```bash
curl http://localhost:18000/health
curl http://localhost:18000/api/buildings
```

API documentation is generated automatically by FastAPI at:

- http://localhost:18000/docs
- http://localhost:18000/redoc
