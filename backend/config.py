"""Application configuration from environment variables."""

from pathlib import Path
from typing import Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings

# backend/ directory; relative paths (e.g. MODEL_PATH) are resolved against it.
BASE_DIR = Path(__file__).resolve().parent

INSECURE_SECRET_KEY = "your-secret-key-change-in-production"


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Core
    DEBUG: bool = False
    SECRET_KEY: str = INSECURE_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DB_USER: str = "planter"
    DB_PASSWORD: str = "plant_password"
    DB_HOST: str = "postgres"
    DB_PORT: int = 5432
    DB_NAME: str = "plant_disease"

    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    PREDICTION_CACHE_TTL: int = 86400

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost"
    ALLOWED_METHODS: str = "GET,POST,PUT,DELETE,OPTIONS"
    ALLOWED_HEADERS: str = "Content-Type,Authorization"

    # ML Model
    MODEL_PATH: str = "app/ml/models/plant_disease_model.keras"
    IMAGE_SIZE: int = 256

    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = BASE_DIR / ".env"
        case_sensitive = True
        extra = "ignore"  # tolerate unrelated/old keys in .env

    @model_validator(mode="after")
    def require_real_secret_in_production(self) -> "Settings":
        """Refuse to start with the placeholder JWT secret unless DEBUG is on."""
        if not self.DEBUG and self.SECRET_KEY == INSECURE_SECRET_KEY:
            raise ValueError(
                "SECRET_KEY is the insecure placeholder. Set SECRET_KEY in the environment "
                "or backend/.env (or set DEBUG=true for local development)."
            )
        return self

    @property
    def DATABASE_URL(self) -> str:
        """Async PostgreSQL connection string."""
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def REDIS_URL(self) -> str:
        """Redis connection string."""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    @property
    def CORS_ORIGINS(self) -> list:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


def get_settings() -> Settings:
    """Get application settings instance."""
    return Settings()
