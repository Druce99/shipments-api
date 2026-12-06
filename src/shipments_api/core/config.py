import sys
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def get_env_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / ".env"

    return Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=get_env_path(),
        extra="ignore",
    )

    database_url: str

    kafka_bootstrap_servers: str
    kafka_topic: str


@lru_cache
def get_settings() -> Settings:
    return Settings()
