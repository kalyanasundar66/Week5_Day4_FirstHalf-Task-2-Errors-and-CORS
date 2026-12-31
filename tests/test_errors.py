
import pytest

from fastapi.testclient import TestClient

from app.main import app, sessions


@pytest.fixture
def client():
    sessions.clear()

    sessions["session-1"] = {
        "session_id": "session-1",
        "messages": []
    }

    with TestClient(app) as test_client:
        yield test_client

    sessions.clear()


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Errors and CORS API is running"
    )


def test_session_not_found(client):
    response = client.get("/sessions/unknown")

    assert response.status_code == 404

    data = response.json()

    assert data["error"] == "not_found"
    assert data["detail"] == "Session not found"
    assert "request_id" in data


def test_message_too_long(client):
    response = client.post(
        "/chat",
        json={
            "session_id": "session-1",
            "message": "A" * 2001
        }
    )

    assert response.status_code == 413

    data = response.json()

    assert data["error"] == "payload_too_large"
    assert data["detail"] == "Message too long"
    assert "request_id" in data


def test_upstream_llm_failure(client):
    response = client.post(
        "/chat",
        json={
            "session_id": "session-1",
            "message": "trigger-upstream-error"
        }
    )

    assert response.status_code == 502

    data = response.json()

    assert data["error"] == "bad_gateway"
    assert data["detail"] == "Upstream LLM failure"
    assert "request_id" in data


def test_successful_chat(client):
    response = client.post(
        "/chat",
        json={
            "session_id": "session-1",
            "message": "Hello FastAPI"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Hello FastAPI"


def test_allowed_cors_origin(client):
    response = client.get(
        "/",
        headers={
            "Origin": "http://localhost:3000"
        }
    )

    assert response.status_code == 200

    assert response.headers[
        "access-control-allow-origin"
    ] == "http://localhost:3000"


def test_blocked_cors_origin(client):
    response = client.get(
        "/",
        headers={
            "Origin": "http://localhost:8080"
        }
    )

    assert response.status_code == 200

    assert "access-control-allow-origin" not in (
        response.headers
    )
