import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database — must be set via environment variables (no hardcoded defaults)
    database_url: str = ""
    database_url_sync: str = ""

    # Redis
    redis_url: str = "redis://localhost:6380/0"

    # APIs
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    finnhub_api_key: str = ""

    # Feishu
    feishu_webhook_url: str = ""

    # Market
    market_timezone: str = "America/New_York"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
