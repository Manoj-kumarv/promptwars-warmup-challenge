"""
Application configuration — all secrets sourced from environment variables.
In production, these are injected by GCP Secret Manager via Cloud Run.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    APP_NAME: str = "CookingPlanner API"
    DEBUG: bool = False
    API_VERSION: str = "v1"

    # Security
    SECRET_KEY: str  # injected at runtime; no default
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 h

    # Database (Cloud SQL / PostgreSQL via unix socket on Cloud Run)
    DATABASE_URL: str  # e.g. postgresql+asyncpg://user:pass@/dbname?host=/cloudsql/...

    # CORS — comma-separated list of allowed origins
    ALLOWED_ORIGINS: str = "http://localhost:5173"

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
