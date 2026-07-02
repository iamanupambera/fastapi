"""
Application configuration using pydantic-settings.

Equivalent to NestJS: @nestjs/config ConfigService + env-validation.util.ts
Loads values from .env file and validates types at startup.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings — validated on startup, fails fast on missing/invalid vars."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    APP_NAME: str = "User CRUD API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"  # development | production | test
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001"
    CORS_ALLOW_CREDENTIALS: bool = True

    # Logging
    LOG_LEVEL: str = "DEBUG"
    LOG_FILE: str = "logs/app.log"

    # Rate Limiting
    RATE_LIMIT_MAX_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    # Trusted Hosts (comma-separated, empty = allow all)
    TRUSTED_HOSTS: str = ""

    # Database URL
    DATABASE_URL: str

    @property
    def async_database_url(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("mysql://"):
            url = url.replace("mysql://", "mysql+aiomysql://", 1)

        # Strip query parameters like ssl-mode=REQUIRED as we pass SSL args via connect_args
        if "?" in url:
            url = url.split("?")[0]

        return url

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.lower() == "development"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def trusted_host_list(self) -> list[str]:
        if not self.TRUSTED_HOSTS.strip():
            return ["*"]
        return [h.strip() for h in self.TRUSTED_HOSTS.split(",") if h.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — created once, reused everywhere."""
    return Settings()
