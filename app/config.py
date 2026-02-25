"""Konfiguracja aplikacji."""
from __future__ import annotations

from typing import Optional
from pydantic import ConfigDict
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")
    """Ustawienia z zmiennych środowiskowych."""

    # Bot
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_WEBHOOK_URL: Optional[str] = None  # opcjonalnie dla webhook

    # Baza danych
    DATABASE_URL: str = "sqlite:///./transport_bot.db"

    # API (opcjonalne - dla integracji z zewnętrznym systemem)
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # Logowanie
    LOG_LEVEL: str = "INFO"

    # Reguły (minuty) – AETR
    MAX_SHIFT_DURATION_MINUTES: int = 540  # 9h
    MAX_DRIVING_WITHOUT_BREAK_MINUTES: int = 270  # 4.5h
    MIN_BREAK_MINUTES: int = 45
    MIN_DAILY_REST_MINUTES: int = 660  # 11h


@lru_cache
def get_settings() -> Settings:
    return Settings()
