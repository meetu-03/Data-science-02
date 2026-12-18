"""Search history API and isolation tests."""
from fastapi.testclient import TestClient


def test_authenticated_history_lifecycle_and_deduplication(client: TestClient, auth_headers: dict[str, str]):
    assert client.get("/api/v1/words/hello", headers=auth_headers).status_code == 200
    assert client.get("/api/v1/words/greeting", headers=auth_headers).status_code == 200
    assert client.get("/api/v1/words/hello", headers=auth_headers).status_code == 200

    history_res = client.get("/api/v1/history", headers=auth_headers)
    assert history_res.status_code == 200
    items = history_res.json()["data"]["items"]
    assert history_res.json()["data"]["total"] == 2
    assert items[0]["word"] == "hello"
    assert items[1]["word"] == "greeting"

    del_res = client.delete(f"/api/v1/history/{items[0]['id']}", headers=auth_headers)
    assert del_res.status_code == 200

    after_del = client.get("/api/v1/history", headers=auth_headers)
    assert after_del.json()["data"]["total"] == 1

    clear_res = client.delete("/api/v1/history", headers=auth_headers)
    assert clear_res.status_code == 200
    assert client.get("/api/v1/history", headers=auth_headers).json()["data"]["total"] == 0


def test_history_requires_authentication_and_enforces_ownership(client: TestClient, auth_headers: dict[str, str]):
    assert client.get("/api/v1/history").status_code == 401

    client.get("/api/v1/words/hello", headers=auth_headers)
    item_id = client.get("/api/v1/history", headers=auth_headers).json()["data"]["items"][0]["id"]

    other = client.post(
        "/api/v1/auth/register",
        json={"name": "Other User", "email": "other@example.com", "password": "OtherPassword123"},
    )
    other_headers = {"Authorization": f"Bearer {other.json()['data']['access_token']}"}
    res = client.delete(f"/api/v1/history/{item_id}", headers=other_headers)
    assert res.status_code == 404
