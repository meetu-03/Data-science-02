"""Unit and error-handling tests for DictionaryService and AudioService."""
from fastapi.testclient import TestClient
from app.services.audio_service import AudioService


def test_audio_service_normalizes_protocol_relative_urls():
    entries = [{"phonetics": [{"audio": ""}, {"audio": "//example.com/audio.mp3", "text": "/tɛst/"}]}]
    assert AudioService.extract_audio_url(entries) == "https://example.com/audio.mp3"
    assert AudioService.extract_phonetic_text(entries) == "/tɛst/"


def test_audio_service_returns_none_when_missing():
    entries = [{"phonetics": [{"audio": "", "text": ""}]}]
    assert AudioService.extract_audio_url(entries) is None
    assert AudioService.extract_phonetic_text(entries) is None


def test_external_api_timeout_handled(client: TestClient):
    res = client.get("/api/v1/words/timeout-word")
    assert res.status_code == 504
    assert res.json()["success"] is False
    assert res.json()["error"]["code"] == "EXTERNAL_API_TIMEOUT"


def test_external_api_rate_limit_handled(client: TestClient):
    res = client.get("/api/v1/words/ratelimit-word")
    assert res.status_code == 429
    assert res.json()["error"]["code"] == "EXTERNAL_API_RATE_LIMIT"


def test_external_api_server_failure_handled(client: TestClient):
    res = client.get("/api/v1/words/serverfail-word")
    assert res.status_code == 502
    assert res.json()["error"]["code"] == "EXTERNAL_API_ERROR"


def test_external_api_invalid_json_handled(client: TestClient):
    res = client.get("/api/v1/words/badjson-word")
    assert res.status_code == 502
    assert res.json()["error"]["code"] == "INVALID_EXTERNAL_RESPONSE"
