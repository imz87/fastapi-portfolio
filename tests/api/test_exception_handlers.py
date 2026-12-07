from fastapi import FastAPI
from fastapi.testclient import TestClient

from main import register_exception_handlers


def test_unexpected_error_returns_generic_problem_details():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/probe")
    def fail() -> None:
        raise RuntimeError("Internal implementation detail")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/probe")

    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json() == {
        "type": "/problems/internal-server-error",
        "title": "Internal Server Error",
        "status": 500,
        "detail": "An unexpected error occurred.",
    }
