# LaunchLoop

LaunchLoop is a full-stack learning and career platform for computer science builders. This repository contains a runnable React/Vite frontend and FastAPI backend with SQLite local persistence and seeded course, project, mentor and internship catalog data.

## Run locally

```powershell
npm install
npm run dev
```

In a second terminal:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --reload
```

On Windows, double-click `start-local.bat` to start both services and open the frontend. PowerShell users can use `./start-local.ps1`.

The frontend runs at `http://localhost:5173`; the API and Swagger docs run at `http://localhost:8000/docs`. Development mode has a small catalog fallback for working before the API starts; production surfaces the API failure instead of masking it with stale data. Student, mentor, recruiter and admin workspace routes are available at `/dashboard`, `/mentor/dashboard`, `/recruiter/dashboard` and `/admin/dashboard` respectively.

After deployment, run the provider-independent smoke check with `FRONTEND_URL=https://your-frontend.example.com API_URL=https://your-api.example.com/api python release_smoke.py`.

Before starting the production API, run `python production_preflight.py` with the production environment variables loaded. It reports missing configuration without printing secret values.

## Environment

Copy `.env.example` to `.env` when deploying and change the JWT secret. Production should use MySQL/PostgreSQL, a managed object store for resumes, HTTPS-only cookies or short-lived access tokens, and an allowlisted `CORS_ORIGINS` value.

## Tests and migrations

```powershell
npm run build
npm test
cd backend
pytest
alembic upgrade head
```

The backend covers authentication, role permissions, course enrollment/progress, timed assessment attempts with autosave and scoring, student profiles and skills, mentor appointments/cancellation, internship applications, portfolio items, resume upload validation, notifications, feedback, recruiter company profiles/pipelines and admin verification/export controls. The Alembic baseline creates the complete SQLAlchemy schema; production deployments should point `DATABASE_URL` at managed MySQL/PostgreSQL and use an object store for resume binaries.

## Deployment

`vercel.json` configures the Vite SPA for Vercel and `render.yaml` configures the FastAPI service for Render. Set `VITE_API_URL` in Vercel and `DATABASE_URL`, `LAUNCHLOOP_SECRET`, `CORS_ORIGINS`, S3 variables and SMTP variables in Render. The Render start command runs `alembic upgrade head` before Uvicorn. Never use the local fallback secret in production.

See [FEATURE_CHECKLIST.md](FEATURE_CHECKLIST.md) for verified scope and [KNOWN_ISSUES.md](KNOWN_ISSUES.md) for release gates and environment-specific limitations.

## Docker and CI

Run `docker compose up --build` for a local containerized stack at `http://localhost:8080`. For a deployed container, pass the API origin at build time, for example `docker build --build-arg VITE_API_URL=https://api.example.com/api .`. GitHub Actions is configured in `.github/workflows/ci.yml` to run the frontend build/tests, backend tests and Alembic migration on pushes and pull requests.
