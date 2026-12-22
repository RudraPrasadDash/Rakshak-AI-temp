"""Health and application error handling tests."""

from fastapi.testclient import TestClient

from backend.app.core.config import Settings
from backend.app.core.exceptions import AppError
from backend.app.main import create_app


def test_application_starts_and_health_endpoint_returns_status() -> None:
    client = TestClient(
        create_app(
            Settings(environment="test", database_url="sqlite+pysqlite:///:memory:")
        )
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Rakshak AI",
        "environment": "test",
    }


def test_application_error_is_handled_centrally() -> None:
    app = create_app(
        Settings(environment="test", database_url="sqlite+pysqlite:///:memory:")
    )

    @app.get("/test-error")
    async def test_error() -> None:
        raise AppError("EXPECTED_ERROR", "Expected failure.", status_code=409)

    response = TestClient(app).get("/test-error")

    assert response.status_code == 409
    assert response.json() == {
        "error": {"code": "EXPECTED_ERROR", "message": "Expected failure."}
    }


def test_unexpected_error_does_not_expose_internal_detail() -> None:
    app = create_app(
        Settings(environment="test", database_url="sqlite+pysqlite:///:memory:")
    )

    @app.get("/test-unexpected-error")
    async def test_unexpected_error() -> None:
        raise RuntimeError("sensitive internal detail")

    response = TestClient(app, raise_server_exceptions=False).get(
        "/test-unexpected-error"
    )

    assert response.status_code == 500
    assert "sensitive internal detail" not in response.text
    assert response.json() == {
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred.",
        }
    }
