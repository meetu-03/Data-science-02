"""Dictionary endpoints, caching, and synonym navigation integration tests."""
from fastapi.testclient import TestClient


def test_word_search_saves_and_uses_cache(client: TestClient, external_api_calls: list[str]):
    first = client.get("/api/v1/words/hello")
    assert first.status_code == 200
    data = first.json()["data"]
    assert data["word"] == "hello"
    assert data["phonetic"] == "/həˈləʊ/"
    assert data["audio_url"] == "https://ssl.gstatic.com/dictionary/static/sounds/20200429/hello--_gb_1.mp3"
    assert data["cached"] is False
    assert "greeting" in data["synonyms"]
    assert "salutation" in data["synonyms"]
    assert "goodbye" in data["antonyms"]
    assert len(external_api_calls) == 1

    second = client.post("/api/v1/words/search", json={"word": "HELLO"})
    assert second.status_code == 200
    assert second.json()["data"]["cached"] is True
    assert len(external_api_calls) == 1


def test_synonym_navigation_and_related_endpoint(client: TestClient):
    res = client.get("/api/v1/words/hello")
    assert res.status_code == 200
    synonyms = res.json()["data"]["synonyms"]
    assert "greeting" in synonyms

    related = client.get("/api/v1/words/hello/related")
    assert related.status_code == 200
    assert "greeting" in related.json()["data"]["synonyms"]

    syn_lookup = client.get("/api/v1/words/greeting")
    assert syn_lookup.status_code == 200
    assert syn_lookup.json()["data"]["word"] == "greeting"
    assert syn_lookup.json()["data"]["audio_url"] is None


def test_sparse_word_missing_audio_example_synonyms(client: TestClient):
    res = client.get("/api/v1/words/sparse")
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["phonetic"] is None
    assert data["audio_url"] is None
    assert data["synonyms"] == []
    assert data["meanings"][0]["definitions"][0]["example"] is None


def test_unknown_and_invalid_words(client: TestClient):
    unknown = client.get("/api/v1/words/qwertyuiopasdf")
    assert unknown.status_code == 404
    assert unknown.json()["success"] is False
    assert unknown.json()["error"]["code"] == "WORD_NOT_FOUND"

    empty = client.post("/api/v1/words/search", json={"word": "   "})
    assert empty.status_code == 422
    assert empty.json()["error"]["code"] == "EMPTY_SEARCH_INPUT"

    invalid = client.get("/api/v1/words/12345!")
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "INVALID_WORD"
