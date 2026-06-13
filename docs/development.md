# Development Guide

## Local Architecture

Shanxi University Dongshan Life OS uses a split frontend/backend architecture.

- `frontend/`: Next.js 15 App Router, TypeScript, TailwindCSS, Shadcn-style local UI components, ECharts.
- `backend/`: FastAPI, SQLAlchemy ORM, Pydantic schemas, Redis-backed cache, RAG service and LLM-compatible client.
- `database/`: seed data and SQL reference schema.
- `seed.py`: root seed command used for local database initialization.

## Run Without Docker

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:DATABASE_URL="sqlite:///./dongshan_dev.db"
$env:REDIS_URL="redis://localhost:6379/0"
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

## Data Model

Core tables:

- `buildings`: campus buildings and POIs.
- `canteens`: canteen windows, dishes, prices, ratings and tags.
- `classrooms`: building, room, capacity, status and favorites.
- `express_stations`: provider, station location, hours and reminders.
- `marketplace_items`: second-hand goods.
- `errands`: runner tasks for package pickup, meal buying, carpooling and part-time jobs.

`database/buildings.json` uses public campus anchors and product demo POIs. Demo data is explicitly marked by `source=demo` after seeding.

## AI Agent

DongshanGPT has two layers:

1. Local RAG retriever: keyword and bigram scoring over curated campus knowledge chunks.
2. Compatible LLM client: OpenAI, Claude and Gemini-style `/chat/completions` APIs.

If no API key is configured, the agent returns a deterministic RAG fallback answer, so the project remains runnable in offline demos.

## Adding Modules

1. Add SQLAlchemy model in `backend/app/models/entities.py`.
2. Add Pydantic schemas in `backend/app/schemas/entities.py`.
3. Add API routes in `backend/app/api/routes.py`.
4. Extend seed logic in `backend/app/db/seed.py`.
5. Add frontend fetch types in `frontend/lib/api.ts`.
6. Add UI controls in `frontend/app/page.tsx` or split into components if the module grows.

## Quality Checks

```bash
cd backend
python -m compileall app

cd ../frontend
npm run typecheck
npm run build
```

