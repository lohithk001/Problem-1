from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "Problem 1"
    assert response.json()["docs"] == "/docs"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_comments_limit_must_be_positive():
    response = client.get(
        "/api/v1/posts/5da58361-eb34-4876-8187-23336823c10c/comments",
        params={"limit": 0},
    )

    assert response.status_code == 422


def test_comments_offset_cannot_be_negative():
    response = client.get(
        "/api/v1/posts/5da58361-eb34-4876-8187-23336823c10c/comments",
        params={"offset": -1},
    )

    assert response.status_code == 422