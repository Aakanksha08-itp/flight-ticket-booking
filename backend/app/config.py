"""Settings loaded from the project-root .env file.

The OpenRouter key lives here and nowhere else. Never print or commit it.
"""

from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root is two folders above this file (backend/app/config.py).
ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


class Settings(BaseSettings):
    """Reads OPENROUTER_API_KEY and OPENROUTER_MODEL from the environment."""

    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")

    openrouter_api_key: str | None = None
    model: str = "openai/gpt-4o-mini"
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]


def get_settings() -> Settings:
    return Settings()
