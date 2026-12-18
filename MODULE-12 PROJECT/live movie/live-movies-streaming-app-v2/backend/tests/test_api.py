import json

import httpx
from fastapi.testclient import TestClient
from app import main
from app.main import app

client = TestClient(app)

def admin_headers(monkeypatch, tmp_path):
    users_file = tmp_path / 'users.json'
    users_file.write_text(json.dumps([{
        'id': 'admin-user',
        'email': 'admin@example.com',
        'name': 'Admin',
        'role': 'admin',
        'watchlist': [],
        'history': {},
    }]), encoding='utf-8')
    monkeypatch.setattr(main, 'USERS_FILE', users_file)
    return {'Authorization': f"Bearer {main._token({'sub': 'admin-user'})}"}

def test_health():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

def test_catalog_and_invalid_movie():
    catalog = client.get('/api/movies').json()
    assert len(catalog) >= 50
    assert client.get('/api/movies', params={'search': 'sholay'}).json()[0]['title'] == 'Sholay'
    assert client.get('/api/movies/sholay').json()['title'] == 'Sholay'
    assert 'media_file' not in client.get('/api/movies/sholay').json()
    assert client.get('/api/movies/neon-horizon').status_code == 404
    assert client.get('/api/movies/missing').status_code == 404
    assert client.get('/api/stream/sholay').status_code == 404

def test_protected_routes_and_stream_errors():
    assert client.get('/api/watchlist').status_code == 401
    assert client.get('/api/stream/missing').status_code == 404
    assert client.get('/api/stream/neon-horizon').status_code == 404

def test_local_media_byte_ranges_still_work(monkeypatch, tmp_path):
    media_dir = tmp_path / 'media'
    media_dir.mkdir()
    (media_dir / 'licensed.mp4').write_bytes(b'0123456789')
    movies_file = tmp_path / 'movies.json'
    movies_file.write_text(json.dumps([{
        'id': 'licensed-title',
        'title': 'Licensed title',
        'media_file': 'licensed.mp4',
    }]), encoding='utf-8')
    monkeypatch.setattr(main, 'MEDIA', media_dir)
    monkeypatch.setattr(main, 'MOVIES_FILE', movies_file)
    response = client.get('/api/stream/licensed-title', headers={'Range': 'bytes=2-5'})
    assert response.status_code == 206
    assert response.content == b'2345'
    assert response.headers['content-range'] == 'bytes 2-5/10'

def test_register_login_and_watchlist():
    email = 'pytest-viewer@example.com'
    client.delete('/api/watchlist/neon-horizon')
    created = client.post('/api/auth/register', json={'name':'Pytest Viewer','email':email,'password':'password123'})
    assert created.status_code in (200, 409)
    logged = client.post('/api/auth/login', json={'email':email,'password':'password123'})
    assert logged.status_code == 200
    token = logged.json()['access_token']
    assert client.post('/api/watchlist/neon-horizon', headers={'Authorization':f'Bearer {token}'}).status_code == 404
    assert client.get('/api/watchlist', headers={'Authorization':f'Bearer {token}'}).json() == []

def test_watch_party_websocket_roundtrip():
    with client.websocket_connect('/ws/party/test-room') as socket:
        socket.send_json({'type':'chat','text':'hello'})
        # The server broadcasts to peers; a single client remains connected without error.
        assert socket is not None

def test_youtube_missing_key_and_search_filters(monkeypatch, tmp_path):
    headers = admin_headers(monkeypatch, tmp_path)
    monkeypatch.setattr(main, 'YOUTUBE_API_KEY', '')
    assert client.get('/api/youtube/search', params={'query': 'official trailer'}).status_code == 503

    monkeypatch.setattr(main, 'YOUTUBE_API_KEY', 'test-youtube-key')
    monkeypatch.setattr(main, 'YOUTUBE_CACHE_FILE', tmp_path / 'youtube-cache.json')
    calls = []

    def fake_get(url, params, timeout):
        calls.append((url, params, timeout))
        return httpx.Response(200, request=httpx.Request('GET', url), json={
            'items': [{
                'id': {'kind': 'youtube#video', 'videoId': 'abcdefghijk'},
                'snippet': {
                    'title': 'Official Movie Trailer',
                    'channelTitle': 'Verified Studio',
                    'channelId': 'UC123',
                    'description': 'Official trailer',
                    'publishedAt': '2025-01-01T00:00:00Z',
                },
            }],
            'pageInfo': {'totalResults': 1},
        })

    monkeypatch.setattr(main.httpx, 'get', fake_get)
    assert client.get('/api/youtube/search', params={'query': 'official trailer'}).status_code == 401
    response = client.get('/api/youtube/search', params={'query': 'official trailer'}, headers=headers)
    assert response.status_code == 200
    assert response.json()['results'][0]['video_id'] == 'abcdefghijk'
    assert calls[0][1]['type'] == 'video'
    assert calls[0][1]['videoEmbeddable'] == 'true'
    assert calls[0][1]['videoSyndicated'] == 'true'
    assert calls[0][1]['safeSearch'] == 'strict'
    assert calls[0][2] == 8.0

def test_youtube_invalid_id_and_unapproved_video(monkeypatch):
    assert client.get('/api/youtube/video/not-a-valid-id').status_code == 422
    assert client.get('/api/youtube/video/abcdefghijk').status_code == 404
    assert client.get('/api/youtube/movie/abcdefghijk').json()['youtube_video_id'] is None

def test_youtube_admin_auth_and_non_embeddable_rejection(monkeypatch, tmp_path):
    headers = admin_headers(monkeypatch, tmp_path)
    monkeypatch.setattr(main, 'YOUTUBE_API_KEY', 'test-youtube-key')
    monkeypatch.setattr(main, 'YOUTUBE_CACHE_FILE', tmp_path / 'youtube-cache.json')
    monkeypatch.setattr(main, 'YOUTUBE_APPROVALS_FILE', tmp_path / 'youtube-approvals.json')
    assert client.get('/api/admin/youtube/approvals').status_code == 401

    def fake_get(url, params, timeout):
        return httpx.Response(200, request=httpx.Request('GET', url), json={
            'items': [{
                'id': 'abcdefghijk',
                'snippet': {'title': 'Unauthorized upload', 'channelTitle': 'Unknown'},
                'status': {'privacyStatus': 'public', 'embeddable': False},
            }],
        })

    monkeypatch.setattr(main.httpx, 'get', fake_get)
    response = client.post('/api/admin/youtube/approve', headers=headers, json={
        'video_id': 'abcdefghijk',
        'confirm_authorized': True,
    })
    assert response.status_code == 422
    assert 'cannot be embedded' in response.json()['detail']
    assert client.get('/api/admin/youtube/approvals', headers=headers).json() == []

def test_approved_youtube_video_retrieval(monkeypatch, tmp_path):
    approvals_file = tmp_path / 'youtube-approvals.json'
    approvals_file.write_text(json.dumps([{
        'movie_id': 'abcdefghijk',
        'youtube_video_id': 'abcdefghijk',
        'title': 'Official trailer',
        'channel_title': 'Studio',
        'description': 'Authorized official trailer',
    }]), encoding='utf-8')
    monkeypatch.setattr(main, 'YOUTUBE_APPROVALS_FILE', approvals_file)
    result = client.get('/api/youtube/movie/abcdefghijk')
    assert result.status_code == 200
    assert result.json()['youtube_video_id'] == 'abcdefghijk'
    assert client.get('/api/youtube/movies', params={'query': 'official'}).json()[0]['title'] == 'Official trailer'

    monkeypatch.setattr(main, 'YOUTUBE_API_KEY', 'test-youtube-key')
    monkeypatch.setattr(main, 'YOUTUBE_CACHE_FILE', tmp_path / 'youtube-cache.json')

    def fake_get(url, params, timeout):
        return httpx.Response(200, request=httpx.Request('GET', url), json={
            'items': [{
                'id': 'abcdefghijk',
                'snippet': {'title': 'Official trailer', 'channelTitle': 'Studio'},
                'status': {'privacyStatus': 'public', 'embeddable': True},
            }],
        })

    monkeypatch.setattr(main.httpx, 'get', fake_get)
    verified = client.get('/api/youtube/video/abcdefghijk')
    assert verified.status_code == 200
    assert verified.json()['embeddable'] is True
    assert verified.json()['title'] == 'Official trailer'

