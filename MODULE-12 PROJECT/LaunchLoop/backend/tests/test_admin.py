"""Admin authorization and word management tests."""
from fastapi.testclient import TestClient


def test_admin_endpoints_reject_non_admin(client: TestClient, auth_headers: dict[str, str]):
    assert client.get("/api/v1/admin/users").status_code == 401
    assert client.get("/api/v1/admin/users", headers=auth_headers).status_code == 403
    assert client.get("/api/v1/admin/words", headers=auth_headers).status_code == 403


def test_admin_can_list_users_words_and_delete_word(
    client: TestClient,
    auth_headers: dict[str, str],
    admin_headers: dict[str, str],
):
    client.get("/api/v1/words/hello", headers=auth_headers)

    users_res = client.get("/api/v1/admin/users", headers=admin_headers)
    assert users_res.status_code == 200
    assert users_res.json()["data"]["total"] >= 2

    words_res = client.get("/api/v1/admin/words", headers=admin_headers)
    assert words_res.status_code == 200
    word_id = words_res.json()["data"]["items"][0]["id"]

    delete_res = client.delete(f"/api/v1/admin/words/{word_id}", headers=admin_headers)
    assert delete_res.status_code == 200
    assert client.get("/api/v1/admin/words", headers=admin_headers).json()["data"]["total"] == 0
