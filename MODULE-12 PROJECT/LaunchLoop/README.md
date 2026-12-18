# LexiPulse – Dictionary and Pronunciation Platform

LexiPulse is a full-stack English dictionary and pronunciation platform built with **React**, **FastAPI**, **SQLAlchemy**, **Alembic**, and **MySQL**. All external dictionary lookups run exclusively through the FastAPI backend, which validates, normalizes, and caches entries in MySQL before serving them to the frontend.

---

## Features

- **Word Search & Normalization**: Search English words with IPA phonetics, parts of speech, ordered definitions, example sentences, synonyms, antonyms, source attribution, and last-updated timestamps.
- **Backend-Only Dictionary Proxy & Caching**: Integrates with `https://api.dictionaryapi.dev/api/v2/entries/en/{word}` via `httpx` with configurable timeouts, retries, response validation, and MySQL persistence (`words`, `meanings`, `definitions`, `synonyms`, `antonyms`, `api_cache`).
- **Dual-Layer Pronunciation System**:
  - Primary: HTML5 `Audio` playback using the dictionary MP3 URL.
  - Fallback: Browser `window.speechSynthesis` (`SpeechSynthesisUtterance`) when MP3 audio is missing or fails.
  - Prevents overlapping audio, cancels speech on word change/unmount, exposes `"Listen"` / `"Playing"` states, and provides keyboard-accessible `aria-label` controls.
- **Interactive Synonym Navigation**: Every synonym renders as an interactive button that searches and loads the target word using cache when available.
- **Search History**:
  - Authenticated users: Persisted in MySQL (`search_history`), deduplicated by `(user_id, word_id)`, click to re-search, delete single items, or clear all history.
  - Guest users: Stored in `localStorage` up to 10 recent words.
- **Authentication & Admin Dashboard**: JWT authentication, Argon2 password hashing (`pwdlib`), protected profile route, and admin endpoints for inspecting users/words and deleting cached entries.
- **Accessible & Responsive UI**: Semantic `<article>` and `<ol>` markup, `aria-live="polite"` status regions, dark/light theme toggle, mobile drawer navigation, and loading skeletons.

---

## Technology Stack

- **Frontend**: React 18, React Router 6, Axios, Lucide Icons, Vite, Vitest, Testing Library
- **Backend**: Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, HTTPX, PyJWT, pwdlib (Argon2)
- **Database**: MySQL 8.0 (`pymysql` + `cryptography`)
- **Containers**: Docker & Docker Compose (Nginx serving built React SPA + Uvicorn FastAPI + MySQL 8.0)

---

## Folder Structure

```text
.
├── .env.example
├── .gitignore
├── docker-compose.yml
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── dependencies/
│   │   ├── middleware/
│   │   └── utils/
│   ├── migrations/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 0001_initial_schema.py
│   ├── tests/
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   ├── layouts/
    │   ├── hooks/
    │   ├── services/
    │   ├── context/
    │   ├── utils/
    │   ├── styles/
    │   ├── tests/
    │   ├── App.jsx
    │   └── main.jsx
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── nginx.conf
    ├── .env.example
    └── Dockerfile
```

---

## Installation & Environment Setup

### 1. Configure Environment Variables

Copy the example environment files and replace placeholders with real values (never commit `.env` files):

```powershell
Copy-Item .env.example .env
Copy-Item backend\.env.example backend\.env
Copy-Item frontend\.env.example frontend\.env
```

Required backend variables (`backend/.env`):
- `DATABASE_URL`: MySQL connection string, e.g. `mysql+pymysql://lexipulse_user:<PASSWORD>@localhost:3306/lexipulse?charset=utf8mb4`
- `JWT_SECRET_KEY`: Random secret string (at least 32 characters in production)
- `CORS_ORIGINS`: Comma-separated allowed frontend origins
- `DICTIONARY_API_BASE_URL`: `https://api.dictionaryapi.dev/api/v2/entries/en` (no API key required)
- `EXTERNAL_API_KEY`: Placeholder (`YOUR_API_KEY_HERE`) for any future keyed external provider

### 2. MySQL Setup (Local)

Create the database and application user in MySQL 8.0:

```sql
CREATE DATABASE lexipulse CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'lexipulse_user'@'localhost' IDENTIFIED BY 'YOUR_STRONG_PASSWORD';
GRANT ALL PRIVILEGES ON lexipulse.* TO 'lexipulse_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. Backend Setup & Database Migrations

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 4. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Frontend dev server: `http://localhost:5173`  
Backend API & Swagger docs: `http://127.0.0.1:8000/docs`

---

## Docker & Production Deployment

Build and start `mysql`, `backend`, and `frontend` using root `.env`:

```powershell
docker compose up --build -d
```

- Frontend (Nginx): `http://localhost:3000`
- Backend API: `http://localhost:8000`
- Health Check: `http://localhost:8000/health`

Production checklist:
1. Set `ENVIRONMENT=production`.
2. Set `JWT_SECRET_KEY` to a high-entropy 32+ character secret.
3. Configure `DATABASE_URL` with strong MySQL credentials and TLS if connecting over a network.
4. Restrict `CORS_ORIGINS` to your production frontend origin(s).
5. Run `alembic upgrade head` prior to serving traffic (handled automatically in `backend/Dockerfile`).

---

## Automated Tests

### Backend Tests (`pytest`)

```powershell
cd backend
pytest -v
```

Covers registration, login, duplicate email, invalid login, protected `/me`, word search, MySQL caching, unknown/invalid words, missing audio/examples/synonyms, external API timeouts/rate limits/failures, search history deduplication and ownership, admin authorization, and database failure handling.

### Frontend Tests (`vitest`)

```powershell
cd frontend
npm test
npm run build
```

Covers `AudioSpeaker` MP3 playback and `speechSynthesis` fallback/cancellation, `SearchBar`, `SearchHistory`, `SynonymButton` navigation, guest 10-word history cap, error banners, and mobile navigation toggle.

---

## REST API Reference (`/api/v1`)

All responses use a consistent JSON envelope:

Success:
```json
{
  "success": true,
  "data": {},
  "message": "Request completed successfully"
}
```

Error:
```json
{
  "success": false,
  "error": {
    "code": "WORD_NOT_FOUND",
    "message": "The requested word 'example' was not found."
  }
}
```

### Endpoints

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Verify API & MySQL connectivity |
| `POST` | `/api/v1/auth/register` | Public | Register a new user account |
| `POST` | `/api/v1/auth/login` | Public | Authenticate and receive JWT |
| `POST` | `/api/v1/auth/logout` | Public | Log out client session |
| `GET` | `/api/v1/auth/me` | Bearer | Get current user profile |
| `GET` | `/api/v1/words/{word}` | Optional | Look up word (cache -> MySQL -> external API) |
| `POST` | `/api/v1/words/search` | Optional | Search word via JSON body `{"word": "..."}` |
| `GET` | `/api/v1/words/{word}/related` | Optional | Get aggregated synonyms and antonyms |
| `GET` | `/api/v1/history` | Bearer | List paginated user search history |
| `DELETE` | `/api/v1/history/{id}` | Bearer | Delete one search history entry |
| `DELETE` | `/api/v1/history` | Bearer | Clear all search history for user |
| `GET` | `/api/v1/admin/users` | Admin | List paginated registered users |
| `GET` | `/api/v1/admin/words` | Admin | List paginated cached words |
| `DELETE` | `/api/v1/admin/words/{id}` | Admin | Delete a cached word and cascaded records |

### Example API Requests

```bash
# Health check
curl http://127.0.0.1:8000/health

# Search a word
curl -X POST http://127.0.0.1:8000/api/v1/words/search \
  -H "Content-Type: application/json" \
  -d '{"word":"serendipity"}'

# Register and fetch profile
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Aria Patel","email":"aria@example.com","password":"StrongPassword123"}'
```

---

## Security Notes

- Passwords are hashed with Argon2 via `pwdlib`; plaintext passwords are never stored or logged.
- External dictionary requests happen solely on the backend; any future API keys stay in backend `.env` only.
- SQLAlchemy ORM parameterized queries prevent SQL injection.
- Security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `X-Request-ID`) and per-IP sliding-window rate limiting are enabled by default.
- Centralized exception handlers return sanitized JSON error codes without exposing stack traces.

---

## Troubleshooting

- **`DATABASE_URL must be configured in production`**: Ensure `.env` exists and `YOUR_MYSQL_PASSWORD_HERE` is replaced with your real MySQL password.
- **`Network Error` in frontend**: Confirm FastAPI is running on `http://127.0.0.1:8000` and `CORS_ORIGINS` includes the frontend origin (`http://localhost:5173`).
- **`EXTERNAL_API_TIMEOUT` or `EXTERNAL_API_ERROR`**: Verify outbound HTTPS access to `https://api.dictionaryapi.dev`; cached words already stored in MySQL continue to resolve cleanly.
- **Audio does not play**: Some words do not include an MP3 file in the upstream dictionary API; LexiPulse automatically falls back to browser `window.speechSynthesis`.
