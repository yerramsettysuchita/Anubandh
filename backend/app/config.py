"""Settings, read only from the environment or the ignored .env file."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8-sig",
        env_ignore_empty=True,
        extra="ignore",
    )

    # SecretStr keeps these values out of reprs, logs and tracebacks.
    sarvam_api_key: SecretStr = SecretStr("")
    sarvam_tts_model_primary: SecretStr = SecretStr("")
    sarvam_tts_model_fallback: str = "bulbul:v4-flash"

    # Without an access code of 12 characters or more, live features refuse everyone.
    access_code: SecretStr = SecretStr("")
    allowed_origins: str = "http://localhost:3000,https://anubandh-self.vercel.app"
    live_minutes_per_day: int = 60


@lru_cache
def get_settings() -> Settings:
    return Settings()
