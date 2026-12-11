import pytest
from fastapi.testclient import TestClient

from incident_extractor.api import app
from incident_extractor.extractor import get_structured_model

NOTE = "tues 2nd shift - line 3 packaging machine jammed, belt looks worn, no injuries."


@pytest.fixture
def client(fake_model):
    app.dependency_overrides[get_structured_model] = lambda: fake_model  # swap the real LLM for the fake
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_extract_returns_a_report(client):
    response = client.post("/extract", json={"note": NOTE})
    assert response.status_code == 200
    assert response.json()["category"] == "equipment"


def test_short_note_is_rejected_before_the_model(client, fake_model):
    assert client.post("/extract", json={"note": "jam"}).status_code == 422
    assert fake_model.calls == []  # the model was never asked, so the bad request cost nothing
