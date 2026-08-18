import pytest
from rest_framework.test import APIClient


@pytest.fixture
def client():
    return APIClient()


def test_catalog(client):
    response = client.get("/api/v1/")
    assert response.status_code == 200
    assert response.json()["labels"] == ["negative", "neutral", "positive"]


def test_health(client, fake_engine):
    response = client.get("/api/v1/health/")
    body = response.json()
    assert response.status_code == 200
    assert body["status"] == "ok"
    assert body["model"] == "fake-transformer"
    assert body["loaded"] is True


def test_analyze_positive(client, fake_engine):
    response = client.post("/api/v1/analyze/", {"text": "I love this"}, format="json")
    body = response.json()
    assert response.status_code == 200
    assert body["label"] == "positive"
    assert body["scores"]["positive"] == 0.9
    assert "model" in body


def test_analyze_negative(client, fake_engine):
    response = client.post(
        "/api/v1/analyze/",
        {"text": "The new release is slow and the docs are confusing."},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["label"] == "negative"


def test_analyze_rejects_empty(client, fake_engine):
    response = client.post("/api/v1/analyze/", {"text": "   "}, format="json")
    assert response.status_code == 400


def test_analyze_rejects_missing(client, fake_engine):
    response = client.post("/api/v1/analyze/", {}, format="json")
    assert response.status_code == 400


def test_batch_analyze(client, fake_engine):
    response = client.post(
        "/api/v1/analyze/batch/",
        {"texts": ["I love this", "The package arrived on Tuesday as scheduled."]},
        format="json",
    )
    body = response.json()
    assert response.status_code == 200
    assert body["count"] == 2
    assert body["results"][0]["label"] == "positive"
    assert body["results"][1]["label"] == "neutral"


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Sentiment Analysis NLP API" in response.content
