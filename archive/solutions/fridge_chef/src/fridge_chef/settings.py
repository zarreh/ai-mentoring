"""All configuration, read from environment variables (or a local .env file)."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: SecretStr | None = None
    llm_model: str = "openai:gpt-5.4-mini"
    app_password: SecretStr | None = None  # None: no password gate (local use only)
    max_calls_per_session: int = 10
    max_upload_mb: int = 8
    max_image_side: int = 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
