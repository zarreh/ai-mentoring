"""No test here calls a real model or needs an API key."""

from pathlib import Path

import pytest

from fridge_chef.settings import get_settings
from fridge_chef.vision import get_model


class FakeModel:
    """Stands in for the chat model: returns `answer` and records what it was sent."""

    def __init__(self, answer):
        self.answer, self.sent = answer, []

    def with_structured_output(self, schema):
        return self

    def invoke(self, messages):
        self.sent.append(messages)
        return self.answer


@pytest.fixture
def fake_model():
    return FakeModel


@pytest.fixture(autouse=True)
def clean_settings(monkeypatch):
    for name in ("OPENAI_API_KEY", "LLM_MODEL", "APP_PASSWORD", "MAX_CALLS_PER_SESSION", "MAX_IMAGE_SIDE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(Path(__file__).parent)  # no .env here, so your real key is never read
    get_settings.cache_clear()
    get_model.cache_clear()
    yield
    get_settings.cache_clear()
    get_model.cache_clear()
