from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from app.data_paths import SQLITE_PATH


class Settings(BaseSettings):
    PROJECT_NAME: str = "Popolo Legislative Standard API"
    ENVIRONMENT: str = "development"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///" + str(SQLITE_PATH)

    # JWT Configuration
    SECRET_KEY: str = "change-me-in-production-use-a-64-char-random-key-here!!!"

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        lower = v.lower()
        placeholder_markers = ("change", "secret", "your-", "placeholder", "changeme")
        if any(marker in lower for marker in placeholder_markers):
            raise ValueError(
                "SECRET_KEY appears to be a placeholder. "
                "Generate a random key: python -c \"import secrets; print(secrets.token_urlsafe(48))\""
            )
        return v
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # OAuth - Google
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/v1/oauth/google/callback"

    # OAuth - Facebook
    FACEBOOK_CLIENT_ID: Optional[str] = None
    FACEBOOK_CLIENT_SECRET: Optional[str] = None
    FACEBOOK_REDIRECT_URI: str = "http://localhost:8000/api/v1/oauth/facebook/callback"

    # OAuth - Instagram
    INSTAGRAM_CLIENT_ID: Optional[str] = None
    INSTAGRAM_CLIENT_SECRET: Optional[str] = None
    INSTAGRAM_REDIRECT_URI: str = "http://localhost:8000/api/v1/oauth/instagram/callback"
    OAUTH_INSTAGRAM_ENABLED: bool = False

    # Frontend & Cookie Settings
    FRONTEND_URL: str = "http://localhost:5173"
    COOKIE_SECURE: bool = False
    COOKIE_ACCESS_MAX_AGE: int = 1800
    COOKIE_REFRESH_MAX_AGE: int = 604800

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173"

    # Rate Limiting
    RATE_LIMIT_TRACKING: str = "10/minute"
    RATE_LIMIT_PUBLIC_READ: str = "120/minute"
    RATE_LIMIT_EXPORT: str = "10/minute"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def google_oauth_enabled(self) -> bool:
        return bool(self.GOOGLE_CLIENT_ID and self.GOOGLE_CLIENT_SECRET)

    @property
    def facebook_oauth_enabled(self) -> bool:
        return bool(self.FACEBOOK_CLIENT_ID and self.FACEBOOK_CLIENT_SECRET)

    @property
    def instagram_oauth_enabled(self) -> bool:
        return bool(self.INSTAGRAM_CLIENT_ID and self.INSTAGRAM_CLIENT_SECRET)


settings = Settings()
