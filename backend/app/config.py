"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime settings for the CodePulse backend."""

    app_host: str = "0.0.0.0"
    app_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    sqlite_url: str = f"sqlite:///{(BACKEND_DIR / 'data' / 'codepulse.db').as_posix()}"

    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "codepulse"
    mongo_fallback_path: str = str(BACKEND_DIR / "data" / "mongo_fallback.json")

    exec_time_limit_sec: float = 2.0
    exec_compile_timeout_sec: float = 10.0
    exec_memory_limit_kb: int = 262144

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
