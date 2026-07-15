from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


# This file lives here:
# backend/src/ai_customer_support_system/config.py
#
# Path(__file__).resolve() gives the absolute path to this file.
#
# parents[0] = backend/src/ai_customer_support_system
# parents[1] = backend/src
# parents[2] = backend
#
# We use this so the backend always finds backend/.env,
# even if a command is run from a different directory.
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """
    Central backend configuration.

    This class reads environment variables from backend/.env and validates them.

    Why use this instead of reading environment variables everywhere?
    - configuration stays in one place
    - settings are typed
    - missing or invalid values are easier to debug
    - API keys can be handled as secrets
    """

    app_name: str = Field(
        default="AI Customer Support System",
        validation_alias="APP_NAME",
    )

    environment: str = Field(
        default="development",
        validation_alias="ENVIRONMENT",
    )

    openai_api_key: SecretStr | None = Field(
        default=None,
        validation_alias="OPENAI_API_KEY",
    )

    groq_api_key: SecretStr | None = Field(
        default=None,
        validation_alias="GROQ_API_KEY",
    )

    openai_model: str = Field(
        default="gpt-5.4-mini",
        validation_alias="OPENAI_MODEL",
    )

    groq_model: str = Field(
        default="llama-3.3-70b-versatile",
        validation_alias="GROQ_MODEL",
    )

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Load settings once and reuse them.

    @lru_cache stores the return value of this function.
    That means Settings() is created once instead of being rebuilt repeatedly.
    """

    return Settings()