"""Application configuration loaded from environment variables."""
from functools import lru_cache
import secrets
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_VALUES = {
    "",
    "YOUR_LONG_RANDOM_JWT_SECRET_KEY_HERE",
    "change-me",
    "replace-with-secret",
}


class Settings(BaseSettings):
    """Typed application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = "development"
    app_name: str = "LexiPulse API"
    api_v1_prefix: str = "/api/v1"

    database_url: str = ""
    db_pool_size: int = 10
    db_max_overflow: int = 20

    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    dictionary_api_base_url: str = "https://api.dictionaryapi.dev/api/v2/entries/en"
    external_api_timeout_seconds: float = 8.0
    external_api_retries: int = 2
    api_cache_ttl_hours: int = 24
    rate_limit_per_minute: int = 60

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in {"development", "test", "production"}:
            return "development"
        return normalized

    @property
    def resolved_database_url(self) -> str:
        url = self.database_url.strip()
        if not url:
            if self.environment == "production":
                raise ValueError("DATABASE_URL must be configured in production.")
            return "sqlite:///./lexipulse_dev.db"
        if "YOUR_MYSQL_PASSWORD_HERE" in url:
            raise ValueError("Replace YOUR_MYSQL_PASSWORD_HERE in DATABASE_URL before connecting to MySQL.")
        return url

    @property
    def resolved_jwt_secret(self) -> str:
        secret = self.jwt_secret_key.strip()
        if secret in _PLACEHOLDER_VALUES:
            if self.environment == "production":
                raise ValueError("JWT_SECRET_KEY must be set to a strong secret in production.")
            return _EPHEMERAL_DEV_SECRET
        if self.environment == "production" and len(secret) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters in production.")
        return secret

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


_EPHEMERAL_DEV_SECRET = secrets.token_urlsafe(48)


@lru_cache
def get_settings() -> Settings:
    return Settings()
