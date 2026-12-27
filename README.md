# AgriMind AI

AgriMind AI is a crop observation and care planning application. A farmer uploads a leaf photo, adds crop context, and receives a visual finding, an agricultural advisory, and dated care tasks. The three agents run in sequence through LangGraph. Findings are provisional; a photo cannot confirm a crop disease.

## Stack

- Frontend: React, Vite, TypeScript, Tailwind CSS, Framer Motion, Recharts, Lucide
- Backend: FastAPI, Pydantic, LangGraph, SQLAlchemy, Alembic
- Database: PostgreSQL, accessed with the pure Python `pg8000` driver
- AI: Gemini Vision and Gemini JSON generation through the server only
- Authentication: JWT bearer tokens and Argon2 password hashes
- Storage: private local image storage for development; private database image storage for deployment

## Requirements

- Python 3.11 or newer
- Node.js 20 or newer
- PostgreSQL 15 or newer, or Docker with the Compose plugin
- A Gemini API key for real analyses

## Setup

Run these commands from the repository root. The examples use PowerShell; equivalent shell commands work elsewhere.

1. Copy the sample configuration:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Edit `.env`. Set `GEMINI_API_KEY` to your Gemini key and replace `JWT_SECRET` with a random value of at least 32 characters. For example, generate one with:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

   Set `DATABASE_URL` to match your PostgreSQL user, password, host and database. The sample URL matches the Compose service. Never place the Gemini key or JWT secret in `frontend/` or commit `.env`.

3. Start PostgreSQL. With Docker Desktop running:

   ```powershell
   docker compose up -d db
   ```

   If Docker is unavailable, create a PostgreSQL database named `agrimind` with the credentials in `DATABASE_URL` using your local PostgreSQL installation.

4. Install backend dependencies and apply the migration:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   cd backend
   ..\.venv\Scripts\python.exe -m alembic upgrade head
   ..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
   ```

   On macOS or Linux, use `.venv/bin/python` instead. The backend reads the root `.env` when started from `backend/`.

5. In another terminal, start the frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

   Open `http://localhost:5173`. API docs are at `http://localhost:8000/docs`. The Vite server proxies `/api` to the backend. For a separately hosted frontend, set `VITE_API_URL` at build time and `FRONTEND_ORIGIN` in the backend environment.

## Deploy on Render

The repository includes a Render Blueprint (`render.yaml`) and a Dockerfile. The Docker image builds the React frontend and serves it from FastAPI, so the site and API share one origin. At startup, the service applies Alembic migrations. The Blueprint creates a PostgreSQL database, generates a JWT signing secret, and sets `IMAGE_STORAGE=database` so uploaded photos survive web service restarts.

Connect this GitHub repository to Render, create a Blueprint from `render.yaml`, and provide `GEMINI_API_KEY` when prompted. Keep the key in Render's environment settings; do not add it to the repository. The service health check is `/api/health`.

The Blueprint uses Render's free web and PostgreSQL plans for a temporary demo. [Free PostgreSQL databases expire after 30 days](https://render.com/docs/free), and the web service can take about a minute to wake after inactivity. For long-term use, upgrade the database plan before it expires. Database image storage also counts toward its 1 GB free storage limit.

## Application flow

`POST /api/crops/analyze` validates JPEG, PNG or WebP content (maximum 8 MB), stores it under a random name, and creates a processing record. LangGraph then runs:

1. **Crop Image Analysis Agent** — Gemini Vision describes visible symptoms, a possible disease, confidence and uncertainty. Unclear images produce no disease claim.
2. **Agricultural Advisory Agent** — uses the image finding and a small curated general guidance base from FAO and CABI. It filters citations to that supplied source list.
3. **Farm Planning Agent** — creates dated daily, weekly and monthly tasks based on the finding and advisory. No weather claims are made because no weather service is configured.

Each agent has its own prompt, input/output schema, logging and error handling. The workflow validates the combined result before saving advisory and plan records. If Gemini is unavailable or `GEMINI_API_KEY` is missing, the analysis is marked failed and the API reports an error. It does **not** return a made-up result.

## API

| Area | Endpoints |
| --- | --- |
| Authentication | `POST /api/auth/register`, `POST /api/auth/login`, `GET/PATCH /api/auth/me` |
| Crop observations | `POST /api/crops/analyze`, `GET /api/crops/history`, `GET/DELETE /api/crops/{id}`, `GET /api/crops/{id}/image` |
| Advisory | `GET /api/advisory/{analysis_id}` |
| Planning | `POST /api/plans/generate`, `GET /api/plans`, `GET /api/plans/{id}`, `PATCH /api/tasks/{id}` |
| Status | `GET /api/health` |

Private endpoints require `Authorization: Bearer <token>`. Analysis, image, advisory, plan and task queries check ownership. `POST /api/plans/generate` returns an existing plan for an analysis when one already exists.

## Crop health timeline

The timeline groups a user's completed analyses by crop name, shows dated symptom descriptions, visual confidence, and care task status. Its summary compares the recorded descriptions. Different photos, lighting and conditions can change the appearance of symptoms; the timeline does not establish disease progression or recovery. For precise field tracking, use a consistent crop name and photo location.

## Tests and checks

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npm test
npm run build
npm audit --audit-level=moderate
```

Backend tests use an in-memory SQLite database to exercise authentication, CRUD, ownership, upload validation and the complete LangGraph path with mocked AI calls. Agent tests validate uncertain images, source filtering and plan dates. The frontend test covers registration and navigation. These tests do not call Gemini or a live PostgreSQL server.

For a local API smoke test without PostgreSQL, set `DATABASE_URL=sqlite:///./agrimind-dev.db` in your shell before running migrations and the backend. This is only a development fallback; the normal configuration uses PostgreSQL.

## Operational notes

- Image files are stored in `backend/uploads/` by default. With `IMAGE_STORAGE=database`, uploaded images are saved in PostgreSQL instead. The image endpoint checks the current user before serving a file. Back up production data.
- `JWT_SECRET` must be at least 32 characters. Use HTTPS and a secure secret in deployment.
- The local knowledge base provides general source guidance, not a disease-specific verified diagnosis. Treatment decisions and pesticide instructions should be confirmed with local agricultural experts and product labels.
- A downloadable text report is available on each result page.

