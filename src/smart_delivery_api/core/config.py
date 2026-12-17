from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings) :

    # Database settings
    DATABASE_NAME : str
    DATABASE_PASSWORD : str
    DATABASE_HOST : str
    DATABASE_PORT : int

    # App settings
    app_name : str = "Smart Delivery Management System."

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

@lru_cache
def get_settings() -> Settings :
    return Settings()