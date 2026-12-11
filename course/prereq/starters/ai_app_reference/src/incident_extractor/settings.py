"""All configuration in one place, read from environment variables (or a local .env file)."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Each field is read from the environment variable of the same name, upper-cased (LLM_MODEL, ...)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: SecretStr | None = None  # SecretStr: never printed in logs or tracebacks
    llm_model: str = "openai:gpt-5.4-mini"
    app_password: SecretStr | None = None  # None means the UI has no password gate (local use only)
    max_note_chars: int = 4000
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them."""
    return Settings()
