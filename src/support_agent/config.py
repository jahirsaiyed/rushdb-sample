from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    compass_api_key: str = ""
    compass_base_url: str = "https://api.core42.ai/v1"
    compass_model: str = "gpt-4o"
    rushdb_url: str = "https://api.rushdb.com"
    rushdb_api_token: str = ""
    redis_url: str = "redis://localhost:6379"
    jwt_secret: str = "change-me-in-production"
    log_level: str = "info"
    ecommerce_db_path: str = "ecommerce_server/ecommerce.db"
    supabase_url: str = ""
    supabase_key: str = ""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
