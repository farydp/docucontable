import json
import os
from functools import lru_cache

from google.oauth2 import service_account
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/docucontable"

    # JWT
    SECRET_KEY: str = "cambia-esto-por-una-clave-segura-de-32-caracteres"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Google Vision
    GOOGLE_APPLICATION_CREDENTIALS: str = "./google-credentials.json"
    GOOGLE_CREDENTIALS_JSON: str = ""  # JSON string para producción (Railway)

    # Google Sheets
    GOOGLE_SHEETS_SCOPES: str = "https://www.googleapis.com/auth/spreadsheets"

    # LLM
    LLM_PROVIDER: str = "claude"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "claude-sonnet-4-20250514"

    # Siigo (fase 2)
    SIIGO_CLIENT_ID: str = ""
    SIIGO_CLIENT_SECRET: str = ""
    SIIGO_API_URL: str = "https://api.siigo.com"

    # App
    UPLOAD_DIR: str = "./uploads"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_google_credentials(scopes: list[str] | None = None):
    """
    Obtiene credenciales de Google desde variable de entorno JSON (producción)
    o desde archivo local (desarrollo).
    """
    settings = get_settings()
    _scopes = scopes or [settings.GOOGLE_SHEETS_SCOPES]

    if settings.GOOGLE_CREDENTIALS_JSON:
        info = json.loads(settings.GOOGLE_CREDENTIALS_JSON)
        return service_account.Credentials.from_service_account_info(info, scopes=_scopes)

    return service_account.Credentials.from_service_account_file(
        settings.GOOGLE_APPLICATION_CREDENTIALS, scopes=_scopes
    )
