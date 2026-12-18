"""Shared pytest fixtures for LexiPulse backend tests."""
from collections.abc import Generator
import os
from pathlib import Path
import sys
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.environ["ENVIRONMENT"] = "test"
os.environ["JWT_SECRET_KEY"] = "test-only-lexipulse-jwt-secret-key-at-least-32-chars"
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

from app.database import Base, get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models.user import User  # noqa: E402
from app.repositories.cache_repository import CacheRepository  # noqa: E402
from app.repositories.history_repository import HistoryRepository  # noqa: E402
from app.repositories.user_repository import UserRepository  # noqa: E402
from app.repositories.word_repository import WordRepository  # noqa: E402
from app.routers.words import get_dictionary_service  # noqa: E402
from app.services.auth_service import AuthService  # noqa: E402
from app.services.dictionary_service import DictionaryService  # noqa: E402


SAMPLE_DICTIONARY_RESPONSE = {
    "hello": [
        {
            "word": "hello",
            "phonetic": "/həˈləʊ/",
            "phonetics": [
                {"text": "/həˈləʊ/", "audio": "//ssl.gstatic.com/dictionary/static/sounds/20200429/hello--_gb_1.mp3"}
            ],
            "meanings": [
                {
                    "partOfSpeech": "exclamation",
                    "definitions": [
                        {
                            "definition": "Used as a greeting or to begin a phone conversation.",
                            "example": "hello there, Katie!",
                            "synonyms": ["greeting", "hi"],
                            "antonyms": ["goodbye"],
                        }
                    ],
                    "synonyms": ["salutation"],
                    "antonyms": [],
                },
                {
                    "partOfSpeech": "noun",
                    "definitions": [
                        {
                            "definition": "An utterance of 'hello'; a greeting.",
                            "example": "she was getting polite nods and hellos from people",
                            "synonyms": [],
                            "antonyms": [],
                        }
                    ],
                },
            ],
            "sourceUrls": ["https://en.wiktionary.org/wiki/hello"],
        }
    ],
    "greeting": [
        {
            "word": "greeting",
            "phonetics": [{"text": "/ˈɡriːtɪŋ/", "audio": ""}],
            "meanings": [
                {
                    "partOfSpeech": "noun",
                    "definitions": [
                        {
                            "definition": "A polite word or sign of welcome or recognition.",
                            "synonyms": ["salutation", "hello"],
                            "antonyms": ["farewell"],
                        }
                    ],
                }
            ],
            "sourceUrls": ["https://en.wiktionary.org/wiki/greeting"],
        }
    ],
    "sparse": [
        {
            "word": "sparse",
            "phonetics": [],
            "meanings": [
                {
                    "partOfSpeech": "adjective",
                    "definitions": [
                        {
                            "definition": "Thinly dispersed or scattered.",
                        }
                    ],
                }
            ],
        }
    ],
}


@pytest.fixture()
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    db_file = tmp_path / "test_lexipulse.db"
    engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def external_api_calls() -> list[str]:
    return []


@pytest.fixture()
def mock_http_client(external_api_calls: list[str]) -> httpx.AsyncClient:
    def handler(request: httpx.Request) -> httpx.Response:
        word = request.url.path.rstrip("/").split("/")[-1]
        external_api_calls.append(word)
        if word == "timeout-word":
            raise httpx.ReadTimeout("Simulated timeout")
        if word == "ratelimit-word":
            return httpx.Response(429, json={"title": "Rate limit"})
        if word == "serverfail-word":
            return httpx.Response(503, json={"title": "Upstream failure"})
        if word == "badjson-word":
            return httpx.Response(200, content=b"not-valid-json")
        if word in SAMPLE_DICTIONARY_RESPONSE:
            return httpx.Response(200, json=SAMPLE_DICTIONARY_RESPONSE[word])
        return httpx.Response(404, json={"title": "No Definitions Found"})

    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


@pytest.fixture()
def client(db_session: Session, mock_http_client: httpx.AsyncClient) -> Generator[TestClient, None, None]:
    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    def override_dictionary_service() -> DictionaryService:
        return DictionaryService(
            word_repo=WordRepository(),
            cache_repo=CacheRepository(),
            history_repo=HistoryRepository(),
            http_client=mock_http_client,
        )

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_dictionary_service] = override_dictionary_service

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def auth_headers(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Aria Patel", "email": "aria@example.com", "password": "StrongPassword123!"},
    )
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin_headers(db_session: Session) -> dict[str, str]:
    auth_service = AuthService(UserRepository())
    admin = User(
        name="Admin User",
        email="admin@lexipulse.test",
        password_hash=auth_service.hash_password("AdminPassword123!"),
        role="admin",
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    token = auth_service.create_access_token(admin)
    return {"Authorization": f"Bearer {token}"}
