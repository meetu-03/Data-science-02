import base64, hashlib, hmac, json, logging, os, re, secrets, time
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Query, Request, Header, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

try:
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
except ImportError:
    MongoClient = None
    class PyMongoError(Exception):
        pass

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
MOVIES_FILE = DATA / "movies.json"
USERS_FILE = DATA / "users.json"
load_dotenv(BASE / ".env")
YOUTUBE_CACHE_FILE = DATA / "youtube_cache.json"
YOUTUBE_APPROVALS_FILE = DATA / "youtube_approvals.json"
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "").strip()
YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"
API_CACHE_TTL_SECONDS = 6 * 60 * 60
logger = logging.getLogger(__name__)

app = FastAPI(title="Live Movies Streaming API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

JWT_SECRET = os.getenv("JWT_SECRET", "development-only-change-me")
MEDIA = BASE / "media"
mongo_client = None
mongo_db = None
database_status = "local-json-fallback"
if os.getenv("MONGODB_URI") and MongoClient:
    try:
        mongo_client = MongoClient(os.getenv("MONGODB_URI"), serverSelectionTimeoutMS=800)
        mongo_client.admin.command("ping")
        mongo_db = mongo_client[os.getenv("MONGODB_DB", "cineverse")]
        database_status = "mongodb-connected"
    except Exception:
        database_status = "mongodb-unavailable-local-json-fallback"

app.mount("/media", StaticFiles(directory=MEDIA), name="media")

class Credentials(BaseModel):
    email: str
    password: str = Field(min_length=8)
    name: str = "Viewer"

class MovieInput(BaseModel):
    title: str
    description: str
    poster: str
    genre: str
    rating: float = 0
    duration: str = ""
    type: str = "VOD"
    year: int = 2025
    media_file: str | None = None

class Progress(BaseModel):
    position: float = 0
    duration: float = 0

class YouTubeApproval(BaseModel):
    video_id: str
    confirm_authorized: bool = False

def _write(path: Path, value: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")
    if mongo_db is not None and path in (MOVIES_FILE, USERS_FILE):
        collection = "movies" if path == MOVIES_FILE else "users"
        mongo_db[collection].delete_many({})
        if value: mongo_db[collection].insert_many([{**item, "_id": item.get("id", secrets.token_urlsafe(8))} for item in value])

def _token(payload: dict) -> str:
    header = base64.urlsafe_b64encode(json.dumps({"alg":"HS256","typ":"JWT"}, separators=(",", ":")).encode()).decode().rstrip("=")
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode().rstrip("=")
    sig = hmac.new(JWT_SECRET.encode(), f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{base64.urlsafe_b64encode(sig).decode().rstrip('=')}"

def _user(authorization: str | None) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Authentication required")
    try:
        head, body, signature = authorization[7:].split(".")
        expected = hmac.new(JWT_SECRET.encode(), f"{head}.{body}".encode(), hashlib.sha256).digest()
        actual = base64.urlsafe_b64decode(signature + "=" * (-len(signature) % 4))
        if not hmac.compare_digest(expected, actual): raise ValueError
        data = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        users = _read(USERS_FILE, [])
        found = next((u for u in users if u["id"] == data["sub"]), None)
        if not found: raise ValueError
        return found
    except (ValueError, KeyError, json.JSONDecodeError):
        raise HTTPException(401, "Invalid or expired token")

def _hash(password: str, salt: str | None = None):
    salt = salt or secrets.token_hex(16)
    return salt, hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180_000).hex()

@app.post("/api/auth/register")
def register(credentials: Credentials):
    users = _read(USERS_FILE, [])
    if any(u["email"].lower() == credentials.email.lower() for u in users): raise HTTPException(409, "Email already registered")
    salt, digest = _hash(credentials.password)
    user = {"id": secrets.token_urlsafe(12), "email": credentials.email.lower(), "name": credentials.name, "salt": salt, "password_hash": digest, "role": "user", "watchlist": [], "history": {}}
    users.append(user); _write(USERS_FILE, users)
    return {"access_token": _token({"sub": user["id"]}), "token_type": "bearer", "user": {k:user[k] for k in ("id","email","name","role")}}

@app.post("/api/auth/login")
def login(credentials: Credentials):
    users = _read(USERS_FILE, [])
    user = next((u for u in users if u["email"] == credentials.email.lower()), None)
    if not user: raise HTTPException(401, "Invalid email or password")
    _, digest = _hash(credentials.password, user["salt"])
    if not hmac.compare_digest(digest, user["password_hash"]): raise HTTPException(401, "Invalid email or password")
    return {"access_token": _token({"sub": user["id"]}), "token_type": "bearer", "user": {k:user[k] for k in ("id","email","name","role")}}

@app.get("/api/auth/me")
def me(authorization: str | None = Header(default=None)):
    u = _user(authorization); return {k:u[k] for k in ("id","email","name","role")}

@app.get("/api/watchlist")
def get_watchlist(authorization: str | None = Header(default=None)):
    u = _user(authorization); ids = set(u.get("watchlist", [])); return [m for m in _read(MOVIES_FILE, []) if m["id"] in ids]

@app.post("/api/watchlist/{movie_id}")
def add_watchlist(movie_id: str, authorization: str | None = Header(default=None)):
    u = _user(authorization); _require_movie(movie_id); users = _read(USERS_FILE, []); target = next(x for x in users if x["id"] == u["id"]); target.setdefault("watchlist", []); target["watchlist"] = sorted(set(target["watchlist"] + [movie_id])); _write(USERS_FILE, users); return {"ok": True}

@app.delete("/api/watchlist/{movie_id}")
def remove_watchlist(movie_id: str, authorization: str | None = Header(default=None)):
    u = _user(authorization); users = _read(USERS_FILE, []); target = next(x for x in users if x["id"] == u["id"]); target["watchlist"] = [x for x in target.get("watchlist", []) if x != movie_id]; _write(USERS_FILE, users); return {"ok": True}

@app.get("/api/history")
def get_history(authorization: str | None = Header(default=None)):
    u = _user(authorization); history = u.get("history", {}); return [{"movie": m, "progress": history[m["id"]]} for m in _read(MOVIES_FILE, []) if m["id"] in history]

@app.put("/api/history/{movie_id}")
def save_history(movie_id: str, progress: Progress, authorization: str | None = Header(default=None)):
    u = _user(authorization); _require_movie(movie_id); users = _read(USERS_FILE, []); target = next(x for x in users if x["id"] == u["id"]); target.setdefault("history", {})[movie_id] = progress.model_dump(); _write(USERS_FILE, users); return {"ok": True}

def _require_movie(movie_id: str):
    movie = next((m for m in _read(MOVIES_FILE, []) if m["id"] == movie_id), None)
    if not movie: raise HTTPException(404, "Movie not found")
    return movie

def _read(path: Path, default: Any) -> Any:
    if mongo_db is not None and path in (MOVIES_FILE, USERS_FILE):
        collection = "movies" if path == MOVIES_FILE else "users"
        records = list(mongo_db[collection].find({}, {"_id": 0}))
        if records: return records
    if not path.exists():
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))

def _api_cache_get(key: str, cache_file: Path, collection: str) -> dict | None:
    now = time.time()
    if mongo_db is not None:
        try:
            cached = mongo_db[collection].find_one({"_id": key})
            return cached.get("payload") if cached and cached.get("expires_at", 0) > now else None
        except PyMongoError:
            logger.warning("%s Mongo cache read failed; using local JSON cache", collection)
    if cache_file.exists():
        local_cache = json.loads(cache_file.read_text(encoding="utf-8"))
        cached = local_cache.get(key)
        if cached and cached.get("expires_at", 0) > now:
            return cached.get("payload")
    return None

def _api_cache_set(key: str, payload: dict, cache_file: Path, collection: str) -> None:
    expires_at = time.time() + API_CACHE_TTL_SECONDS
    if mongo_db is not None:
        try:
            mongo_db[collection].replace_one(
                {"_id": key},
                {"_id": key, "expires_at": expires_at, "payload": payload},
                upsert=True,
            )
            return
        except PyMongoError:
            logger.warning("%s Mongo cache write failed; using local JSON cache", collection)
    local_cache = {}
    if cache_file.exists():
        local_cache = json.loads(cache_file.read_text(encoding="utf-8"))
    local_cache[key] = {"expires_at": expires_at, "payload": payload}
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(local_cache, indent=2), encoding="utf-8")

def _youtube_request(path: str, params: dict[str, Any]) -> dict:
    if not YOUTUBE_API_KEY:
        raise HTTPException(503, "YouTube API key is missing. Set YOUTUBE_API_KEY in the backend environment.")
    cache_key = f"{path}?{json.dumps(params, sort_keys=True, separators=(',', ':'))}"
    cached = _api_cache_get(cache_key, YOUTUBE_CACHE_FILE, "youtube_cache")
    if cached is not None:
        return cached
    try:
        response = httpx.get(
            f"{YOUTUBE_API_BASE}{path}",
            params={**params, "key": YOUTUBE_API_KEY},
            timeout=8.0,
        )
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "YouTube API request timed out. Please try again.") from exc
    except httpx.RequestError as exc:
        raise HTTPException(502, "Could not connect to YouTube. Please try again later.") from exc
    try:
        payload = response.json()
    except ValueError:
        payload = None
    if response.status_code == 403:
        error_payload = payload if isinstance(payload, dict) else {}
        errors = error_payload.get("error", {}).get("errors", [])
        reason = errors[0].get("reason") if errors else ""
        if reason in ("quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"):
            raise HTTPException(429, "YouTube Data API quota exceeded. Try again after quota reset.")
        if reason in ("keyInvalid", "accessNotConfigured"):
            raise HTTPException(502, "YouTube API key is invalid or the YouTube Data API v3 is not enabled.")
        raise HTTPException(502, "YouTube API rejected the request. Check the API key and Google Cloud setup.")
    if response.status_code == 404:
        raise HTTPException(404, "YouTube video was not found.")
    if response.status_code == 429:
        raise HTTPException(429, "YouTube API rate limit reached. Please try again later.")
    if response.is_error:
        raise HTTPException(502, f"YouTube API returned an error (HTTP {response.status_code}).")
    if not isinstance(payload, dict):
        raise HTTPException(502, "YouTube API returned an invalid response.")
    _api_cache_set(cache_key, payload, YOUTUBE_CACHE_FILE, "youtube_cache")
    return payload

def _validate_youtube_video_id(video_id: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise HTTPException(422, "Invalid YouTube video ID.")

def _youtube_search(query: str, page_token: str | None = None) -> dict:
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "videoEmbeddable": "true",
        "videoSyndicated": "true",
        "safeSearch": "strict",
        "maxResults": 25,
    }
    if page_token:
        params["pageToken"] = page_token
    payload = _youtube_request(
        "/search",
        params,
    )
    results = []
    for item in payload.get("items", []):
        video_id = item.get("id", {}).get("videoId")
        snippet = item.get("snippet", {})
        if not video_id:
            continue
        results.append({
            "video_id": video_id,
            "title": snippet.get("title", ""),
            "channel_title": snippet.get("channelTitle", ""),
            "channel_id": snippet.get("channelId", ""),
            "description": snippet.get("description", ""),
            "published_at": snippet.get("publishedAt", ""),
            "thumbnail_url": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
            "embeddable": True,
        })
    return {
        "results": results,
        "next_page_token": payload.get("nextPageToken"),
        "total_results": payload.get("pageInfo", {}).get("totalResults", len(results)),
    }

def _youtube_video_details(video_id: str) -> dict:
    _validate_youtube_video_id(video_id)
    payload = _youtube_request(
        "/videos",
        {"part": "snippet,status,contentDetails", "id": video_id},
    )
    items = payload.get("items", [])
    if not items:
        raise HTTPException(404, "YouTube video was not found.")
    item = items[0]
    snippet = item.get("snippet", {})
    status = item.get("status", {})
    return {
        "video_id": video_id,
        "title": snippet.get("title", ""),
        "channel_title": snippet.get("channelTitle", ""),
        "channel_id": snippet.get("channelId", ""),
        "description": snippet.get("description", ""),
        "published_at": snippet.get("publishedAt", ""),
        "thumbnail_url": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
        "privacy_status": status.get("privacyStatus", ""),
        "embeddable": status.get("embeddable") is True,
    }

def _youtube_approvals() -> list[dict]:
    if mongo_db is not None:
        try:
            return list(mongo_db.youtube_approvals.find({}, {"_id": 0}))
        except PyMongoError:
            logger.warning("YouTube approval Mongo read failed; using local JSON fallback")
    if not YOUTUBE_APPROVALS_FILE.exists():
        return []
    return json.loads(YOUTUBE_APPROVALS_FILE.read_text(encoding="utf-8"))

def _save_youtube_approval(approval: dict) -> None:
    if mongo_db is not None:
        try:
            mongo_db.youtube_approvals.replace_one(
                {"_id": approval["youtube_video_id"]},
                {**approval, "_id": approval["youtube_video_id"]},
                upsert=True,
            )
            return
        except PyMongoError:
            logger.warning("YouTube approval Mongo write failed; using local JSON fallback")
    approvals = [
        item for item in _youtube_approvals()
        if item["youtube_video_id"] != approval["youtube_video_id"]
    ]
    approvals.append(approval)
    YOUTUBE_APPROVALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    YOUTUBE_APPROVALS_FILE.write_text(json.dumps(approvals, indent=2), encoding="utf-8")

def _require_admin(authorization: str | None) -> dict:
    user = _user(authorization)
    if user.get("role") != "admin":
        raise HTTPException(403, "Admin access required")
    return user

@app.get("/api/youtube/search")
def youtube_search(
    query: str = Query(min_length=1),
    page_token: str | None = Query(default=None, alias="pageToken"),
    authorization: str | None = Header(default=None),
):
    if not YOUTUBE_API_KEY:
        raise HTTPException(503, "YouTube API key is missing. Set YOUTUBE_API_KEY in the backend environment.")
    _require_admin(authorization)
    return _youtube_search(query, page_token)

@app.get("/api/youtube/movies")
def youtube_movies(query: str = Query("")):
    needle = query.strip().casefold()
    approvals = _youtube_approvals()
    if needle:
        approvals = [
            item for item in approvals
            if needle in item["title"].casefold()
            or needle in item["channel_title"].casefold()
            or needle in item.get("description", "").casefold()
        ]
    return sorted(approvals, key=lambda item: item["title"].casefold())

@app.get("/api/youtube/movie/{movie_id}")
def youtube_movie(movie_id: str):
    approved = next(
        (
            item for item in _youtube_approvals()
            if item["movie_id"] == movie_id or item["youtube_video_id"] == movie_id
        ),
        None,
    )
    return {
        "movie_id": movie_id,
        "youtube_video_id": approved["youtube_video_id"] if approved else None,
        "video": approved,
    }

@app.get("/api/youtube/video/{video_id}")
def youtube_video(video_id: str):
    _validate_youtube_video_id(video_id)
    approved = next(
        (item for item in _youtube_approvals() if item["youtube_video_id"] == video_id),
        None,
    )
    if not approved:
        raise HTTPException(404, "This video has not been approved for Cineverse.")
    details = _youtube_video_details(video_id)
    return {**approved, **details}

@app.get("/api/admin/youtube/approvals")
def admin_youtube_approvals(authorization: str | None = Header(default=None)):
    _require_admin(authorization)
    return _youtube_approvals()

@app.get("/api/admin/youtube/search")
def admin_youtube_search(
    query: str = Query(min_length=1),
    page_token: str | None = Query(default=None, alias="pageToken"),
    authorization: str | None = Header(default=None),
):
    _require_admin(authorization)
    return _youtube_search(query, page_token)

@app.get("/api/admin/youtube/video/{video_id}")
def admin_youtube_video(
    video_id: str,
    authorization: str | None = Header(default=None),
):
    _require_admin(authorization)
    return _youtube_video_details(video_id)

@app.post("/api/admin/youtube/approve")
def admin_approve_youtube(
    approval: YouTubeApproval,
    authorization: str | None = Header(default=None),
):
    user = _require_admin(authorization)
    if not approval.confirm_authorized:
        raise HTTPException(400, "Confirm that this video is authorized before approval.")
    details = _youtube_video_details(approval.video_id)
    if not details["embeddable"]:
        raise HTTPException(422, "This YouTube video cannot be embedded.")
    if details["privacy_status"] != "public":
        raise HTTPException(422, "Only public YouTube videos can be approved.")
    record = {
        "movie_id": approval.video_id,
        "youtube_video_id": approval.video_id,
        "title": details["title"],
        "channel_title": details["channel_title"],
        "channel_id": details["channel_id"],
        "description": details["description"],
        "published_at": details["published_at"],
        "thumbnail_url": details["thumbnail_url"],
        "approved_by": user["id"],
        "approved_at": int(time.time()),
    }
    _save_youtube_approval(record)
    return record

@app.delete("/api/admin/youtube/approve/{video_id}")
def admin_remove_youtube_approval(
    video_id: str,
    authorization: str | None = Header(default=None),
):
    _require_admin(authorization)
    _validate_youtube_video_id(video_id)
    existing = _youtube_approvals()
    approvals = [item for item in existing if item["youtube_video_id"] != video_id]
    if len(approvals) == len(existing):
        raise HTTPException(404, "No approved YouTube video exists for this movie.")
    if mongo_db is not None:
        try:
            mongo_db.youtube_approvals.delete_one({"_id": video_id})
        except PyMongoError:
            logger.warning("YouTube approval Mongo delete failed; using local JSON fallback")
    YOUTUBE_APPROVALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    YOUTUBE_APPROVALS_FILE.write_text(json.dumps(approvals, indent=2), encoding="utf-8")
    return {"ok": True}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "live-movies-api", "database": database_status, "version": "2.0.0"}

@app.get("/api/movies")
def list_movies(search: str = Query(""), genre: str = Query("")):
    movies = _read(MOVIES_FILE, [])
    search, genre = search.lower().strip(), genre.lower().strip()
    return [m for m in movies if (not search or search in m["title"].lower() or search in m["description"].lower()) and (not genre or genre == m["genre"].lower())]

@app.get("/api/movies/{movie_id}")
def movie_detail(movie_id: str):
    for movie in _read(MOVIES_FILE, []):
        if movie["id"] == movie_id:
            return movie
    raise HTTPException(404, "Movie not found")

@app.get("/api/genres")
def genres():
    return sorted({m["genre"] for m in _read(MOVIES_FILE, [])})

@app.get("/api/stream/{movie_id}")
def stream_movie(movie_id: str, request: Request):
    movie = _require_movie(movie_id); filename = movie.get("media_file")
    if not filename: raise HTTPException(404, "No licensed media file configured for this title")
    safe = Path(filename).name
    path = (MEDIA / safe).resolve()
    if path.parent != MEDIA.resolve() or not path.exists(): raise HTTPException(404, "Media file not found")
    size = path.stat().st_size; range_header = request.headers.get("range")
    start, end = 0, min(size - 1, 1024 * 1024 - 1)
    status = 200
    if range_header:
        match = re.fullmatch(r"bytes=(\d+)-(\d*)", range_header)
        if not match: raise HTTPException(416, "Invalid byte range")
        start = int(match.group(1)); end = min(int(match.group(2)) if match.group(2) else start + 1024 * 1024 - 1, start + 1024 * 1024 - 1, size - 1)
        if start >= size: raise HTTPException(416, "Range not satisfiable")
        status = 206
    def chunks():
        with path.open("rb") as file:
            file.seek(start); remaining = end - start + 1
            while remaining:
                block = file.read(min(1024 * 1024, remaining))
                if not block: break
                remaining -= len(block); yield block
    headers = {"Accept-Ranges":"bytes", "Content-Length":str(end-start+1), "Content-Range":f"bytes {start}-{end}/{size}"}
    return StreamingResponse(chunks(), status_code=status, media_type="video/mp4", headers=headers)

@app.get("/api/admin/users")
def admin_users(authorization: str | None = Header(default=None)):
    u = _user(authorization)
    if u.get("role") != "admin": raise HTTPException(403, "Admin access required")
    return [{k:x[k] for k in ("id","email","name","role")} for x in _read(USERS_FILE, [])]

@app.post("/api/admin/movies")
def admin_add_movie(movie: MovieInput, authorization: str | None = Header(default=None)):
    u = _user(authorization)
    if u.get("role") != "admin": raise HTTPException(403, "Admin access required")
    movies = _read(MOVIES_FILE, []); item = movie.model_dump(); item["id"] = re.sub(r"[^a-z0-9]+", "-", movie.title.lower()).strip("-"); movies.append(item); _write(MOVIES_FILE, movies); return item

@app.put("/api/admin/movies/{movie_id}")
def admin_edit_movie(movie_id: str, movie: MovieInput, authorization: str | None = Header(default=None)):
    u = _user(authorization)
    if u.get("role") != "admin": raise HTTPException(403, "Admin access required")
    movies = _read(MOVIES_FILE, []); item = next((x for x in movies if x["id"] == movie_id), None)
    if not item: raise HTTPException(404, "Movie not found")
    item.update(movie.model_dump()); _write(MOVIES_FILE, movies); return item

@app.delete("/api/admin/movies/{movie_id}")
def admin_delete_movie(movie_id: str, authorization: str | None = Header(default=None)):
    u = _user(authorization)
    if u.get("role") != "admin": raise HTTPException(403, "Admin access required")
    movies = _read(MOVIES_FILE, []); kept = [x for x in movies if x["id"] != movie_id]
    if len(kept) == len(movies): raise HTTPException(404, "Movie not found")
    _write(MOVIES_FILE, kept); return {"ok": True}

party_rooms: dict[str, set[WebSocket]] = {}
@app.websocket("/ws/party/{room_id}")
async def party(websocket: WebSocket, room_id: str):
    await websocket.accept(); party_rooms.setdefault(room_id, set()).add(websocket)
    try:
        while True:
            message = await websocket.receive_json()
            for peer in list(party_rooms[room_id]):
                if peer is not websocket:
                    await peer.send_json(message)
    except (WebSocketDisconnect, RuntimeError):
        party_rooms.get(room_id, set()).discard(websocket)

