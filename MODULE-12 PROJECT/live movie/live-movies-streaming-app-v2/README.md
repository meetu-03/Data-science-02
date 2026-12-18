# Cineverse — Live Movies Streaming App v2

Cineverse uses React + Vite, React Router, and Python FastAPI. YouTube Data API v3 provides YouTube video metadata. Public listings contain only YouTube videos that an administrator has reviewed and approved.

## Requirements

- Python 3.11+
- Node.js 18+ and npm
- MongoDB (optional; local JSON is used when MongoDB is not configured)
- YouTube Data API v3 key for administrator search and video validation

## Environment variables

Copy `backend/.env.example` to `backend/.env` and configure:

```dotenv
YOUTUBE_API_KEY=your_youtube_data_api_v3_key
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=cineverse
JWT_SECRET=use-a-long-random-secret
CORS_ORIGINS=http://localhost:5173
```

The YouTube API key and other secrets are read only by FastAPI. Never put them in React source or a `VITE_*` variable. `frontend/.env.example` sets `VITE_API_URL=http://localhost:8000/api` for local development; production should use `VITE_API_URL=/api`.

## Google Cloud and YouTube API setup

1. Create or select a project in Google Cloud Console.
2. Enable **YouTube Data API v3**.
3. Create an API key, restrict it to YouTube Data API v3, and set it as backend `YOUTUBE_API_KEY`.
4. Monitor quota in Google Cloud Console. Search requests consume more quota than video detail lookups; API results are cached for six hours.

Search requests use YouTube's `type=video`, `videoEmbeddable=true`, `videoSyndicated=true`, and `safeSearch=strict` filters. These filters do not prove a video is authorized by its rights holder. Administrators must independently review the channel and rights and explicitly confirm authorization before approval. Only public, embeddable videos can be approved.

YouTube metadata includes titles, channels, publication dates, descriptions, and thumbnails. It does not provide movie ratings or genres; the interface does not invent or display those values.

## Local development

From PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit backend/.env with the API key and a long random JWT_SECRET.
python -m uvicorn app.main:app --reload --env-file .env --port 8000
```

In another terminal:

```powershell
cd frontend
npm ci
npm run dev -- --host localhost --port 5173
```

The frontend is at `http://localhost:5173`, the API health check at `http://localhost:8000/api/health`, and FastAPI docs at `http://localhost:8000/docs`. If MongoDB is not reachable, approved videos and API cache entries use JSON files under `backend/data`. With MongoDB configured, they use MongoDB collections.

## Features and routes

- `/bollywood` and `/browse`: local Bollywood title catalog and search
- `/youtube-movies`: searchable catalog of administrator-approved YouTube videos only
- `/youtube-watch/:video_id`: privacy-enhanced YouTube embed and an Open on YouTube fallback
- `/admin/youtube`: protected YouTube search, preview, approval, and removal
- Existing authentication, watchlist, history, profile, and local media byte-range streaming remain available.

Public YouTube endpoints:

- `GET /api/youtube/movies?query=` — approved catalog and title/channel/description search
- `GET /api/youtube/movie/{movie_id}` — approved source for a catalog movie ID; `youtube_video_id` is null until a source is approved
- `GET /api/youtube/video/{video_id}` — retrieve and revalidate an approved video

Administrator endpoints:

- `GET /api/admin/youtube/search?query=`
- `GET /api/admin/youtube/video/{video_id}`
- `GET /api/admin/youtube/approvals`
- `POST /api/admin/youtube/approve`
- `DELETE /api/admin/youtube/approve/{video_id}`

Admin endpoints require a user whose `role` is `admin`. Promote the initial admin account through a controlled operator procedure; never expose or display passwords or password hashes.

## Vercel deployment

The repository root `vercel.json` builds the Vite frontend and routes `/api/*` to FastAPI in `api/index.py`. Deploy from this project directory:

```powershell
npm install -g vercel
vercel login
vercel
vercel --prod
```

Configure `YOUTUBE_API_KEY`, `MONGODB_URI`, `MONGODB_DB`, `JWT_SECRET`, `CORS_ORIGINS`, and `VITE_API_URL=/api` in Vercel. Keep API keys server-side. Production playback uses only administrator-approved YouTube embeds or other legally authorized sources configured by the operator.

## Legal limitations

YouTube Data API metadata does not grant movie playback rights. An embeddable video is not automatically licensed or authorized. Do not scrape YouTube or streaming services, download or copy YouTube videos, extract direct media URLs, or distribute unauthorized copyrighted movies. The app stores only YouTube video IDs and metadata; the iframe uses YouTube's privacy-enhanced embed host. Local FastAPI byte-range streaming remains limited to configured user-owned, public-domain, or licensed media.
