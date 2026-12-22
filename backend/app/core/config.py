"""Typed application configuration."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables and optional .env files."""

    model_config = SettingsConfigDict(
        env_file=("backend/.env", ".env"),
        env_prefix="RAKSHAK_",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(default="Rakshak AI", min_length=1)
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    database_url: str = f"sqlite:///{Path(__file__).resolve().parents[3] / 'rakshak.db'}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-level settings singleton."""

    return Settings()
