"""Database failure, health check, and security header tests."""
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from app.database import get_db
from app.main import create_app


def test_health_endpoint_and_security_headers(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["success"] is True
    assert res.json()["data"]["status"] == "healthy"
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["X-Frame-Options"] == "DENY"


def test_database_failure_returns_503_without_stack_trace():
    app = create_app()

    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise SQLAlchemyError("Simulated connection failure")

    def override_broken_db():
        yield BrokenSession()

    app.dependency_overrides[get_db] = override_broken_db
    with TestClient(app, raise_server_exceptions=False) as test_client:
        res = test_client.get("/health")
        assert res.status_code == 503
        body = res.json()
        assert body["success"] is False
        assert body["error"]["code"] == "DATABASE_ERROR"
        assert "Traceback" not in str(body)
