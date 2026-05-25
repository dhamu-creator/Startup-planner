import pytest


def test_analyze_startup_idea(client):
    response = client.post(
        "/api/analyze",
        json={"idea": "A mobile app for finding local events", "language": "English"},
        timeout=30,
    )
    assert response.status_code == 200
    assert "result" in response.json()
    assert len(response.json()["result"]) > 0


def test_analyze_missing_idea(client):
    response = client.post(
        "/api/analyze",
        json={"idea": "", "language": "English"},
    )
    assert response.status_code == 400
