"""Application configuration loaded from environment variables."""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "PulseWatch API"
    ENVIRONMENT: str = "development"

    JWT_SECRET_KEY: str = "pulsewatch-dev-secret-change-in-production-9f8e7d6c5b4a"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    DATABASE_URL: str = "sqlite:///./pulsewatch.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"

    TELEGRAM_BOT_TOKEN: str = ""

    WEATHER_PROVIDER: str = "open-meteo"
    OPENWEATHER_API_KEY: str = ""

    GODFATHER_AI_API_URL: str = ""
    GODFATHER_AI_API_KEY: str = ""
    GODFATHER_AI_ENABLED: bool = False

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
