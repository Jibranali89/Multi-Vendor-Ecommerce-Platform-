"""Reads settings from the .env file so secrets never live in code."""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    # Email verification
    FRONTEND_URL: str = "http://localhost:8501"
    VERIFY_TOKEN_EXPIRE_HOURS: int = 24
    # Optional SMTP. If not set, the verification link is printed in the backend terminal.
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: Optional[str] = None

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
