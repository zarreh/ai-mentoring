"""Shared test fixtures. No test here calls a real model or needs an API key."""

from pathlib import Path

import pytest

from incident_extractor.schema import IncidentReport
from incident_extractor.settings import get_settings

SAMPLE = IncidentReport(
    summary="Packaging machine jammed on line 3",
    category="equipment",
    severity=3,
    location="Line 3",
    action_items=["Inspect belt", "Check bearing"],
    needs_followup=True,
)


class FakeModel:
    """Stands in for the structured LLM: records what it was sent and returns SAMPLE."""

    def __init__(self):
        self.calls = []

    def invoke(self, messages):
        self.calls.append(messages)
        return SAMPLE


@pytest.fixture
def sample_report():
    return SAMPLE


@pytest.fixture
def fake_model():
    return FakeModel()


@pytest.fixture(autouse=True)
def clean_settings(monkeypatch):
    """Each test starts from known settings, whatever is in your shell or .env."""
    for name in ("OPENAI_API_KEY", "LLM_MODEL", "APP_PASSWORD", "MAX_NOTE_CHARS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(Path(__file__).parent)  # no .env in tests/, so your real key is never read
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
