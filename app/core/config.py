from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Secunda Directory API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/secunda"
    api_key: str = "api-key"
    default_limit: int = 20
    max_limit: int = 100


@lru_cache
def get_settings() -> Settings:
    return Settings()
