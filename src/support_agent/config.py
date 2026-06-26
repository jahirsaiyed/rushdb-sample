from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    rushdb_url: str = "https://api.rushdb.com"
    rushdb_api_token: str = ""
    redis_url: str = "redis://localhost:6379"
    jwt_secret: str = "change-me-in-production"
    log_level: str = "info"
    ecommerce_db_path: str = "ecommerce_server/ecommerce.db"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
