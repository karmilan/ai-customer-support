# AI Customer Support Platform

A full-stack customer support application with a FastAPI backend and a React frontend. It provides ticket management, AI-assisted ticket analysis and reply suggestions, agent workflows, and a support dashboard.

## Features

- Customer registration and JWT authentication with customer, agent, and admin roles
- Ticket creation, assignment, filtering, status updates, and threaded messages
- AI ticket analysis and suggested replies through the Groq API
- Agent review and approval of suggested replies before they are sent
- Ticket routing, customer resolution confirmation, and dashboard analytics
- PostgreSQL persistence with SQLAlchemy and Alembic migrations

## Requirements

- Python 3.13+
- [`uv`](https://docs.astral.sh/uv/)
- Node.js 20.19+ or 22.12+
- Docker Desktop (for the local PostgreSQL service)

## Local setup

### 1. Start PostgreSQL

From the repository root:

```powershell
docker compose up -d postgres
```

The local database defaults are documented in `docker-compose.yml`. These credentials are for local development only.

### 2. Configure and run the backend

```powershell
Set-Location backend
Copy-Item .env.example .env
```

Edit `backend/.env` before starting the API:

- Set `JWT_SECRET_KEY` to a unique random value. Generate one with:
  ```powershell
  python -c "import secrets; print(secrets.token_urlsafe(48))"
  ```
- Set unique `DEMO_ADMIN_PASSWORD` and `DEMO_AGENT_PASSWORD` values. The demo accounts are created on startup; never use demo credentials in a deployed environment.
- Leave `GROQ_API_KEY` blank to run without AI features, or set your own Groq API key to enable them.
- The example `DATABASE_URL` is configured for the local Docker PostgreSQL service.

Then install dependencies, apply migrations, and start the API:

```powershell
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: <http://127.0.0.1:8000/docs>

### 3. Configure and run the frontend

In a second terminal, from the repository root:

```powershell
Set-Location frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

Frontend: <http://localhost:5173>

## Useful commands

Run from the relevant project directory:

```powershell
# Backend, from backend\
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Frontend, from frontend\
npm run lint
npm run build
```

## API overview

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `/api/v1/tickets` — ticket and message workflows
- `/api/v1/ai-responses` — review and approval workflows
- `/api/v1/dashboard` — dashboard data
- `GET /health` and `GET /api/v1/health`

See the interactive API documentation at `/docs` while the backend is running.

## Before publishing or deploying

- Keep `.env` files out of Git. The repository `.gitignore` excludes local environment files while allowing `.env.example`.
- Replace every example value in `.env` with values appropriate for your environment.
- Use unique demo-account passwords and a strong, unique JWT signing key. Do not deploy with development defaults.
- Rotate any credential that has been exposed, and check the staged file list before committing.
