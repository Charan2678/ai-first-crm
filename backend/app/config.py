from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI-First CRM HCP Interaction Logger"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/hcp_crm"
    groq_api_key: str = ""
    groq_model_primary: str = "gemma2-9b-it"
    groq_model_fallback: str = "llama-3.3-70b-versatile"
    cors_origins_raw: str = Field(default="http://localhost:5173", alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins_raw.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
