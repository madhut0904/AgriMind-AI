from functools import lru_cache
from typing import Literal
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+pg8000://agrimind:agrimind@localhost:5432/agrimind"
    jwt_secret: str
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    frontend_origin: str = "http://localhost:5173"
    image_storage: Literal["local", "database"] = "local"
    upload_dir: str = "uploads"
    max_image_bytes: int = 8 * 1024 * 1024
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")

    @field_validator("database_url")
    @classmethod
    def use_pg8000(cls, value: str) -> str:
        if value.startswith("postgres://"):
            return "postgresql+pg8000://" + value[len("postgres://"):]
        if value.startswith("postgresql://"):
            return "postgresql+pg8000://" + value[len("postgresql://"):]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()

