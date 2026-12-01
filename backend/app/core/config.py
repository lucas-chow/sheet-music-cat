"""Settings read from the environment.

Only this module reads the environment; everything else imports `settings`
(DEV-CFG-02). Every variable is documented in `docker/.env.example`
(DEV-CFG-03).
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """The application's configuration."""

    model_config = SettingsConfigDict(env_prefix="SMC_", extra="ignore")

    data_dir: Path = Path("data")
    database_path: Path = Path("data/sheet_music.db")
    model_dir: Path = Path("models")
    max_upload_mb: int = 32
    omr_engine: str = "homr"
    log_level: str = "INFO"

    # The Vision LLM fallback is optional and off unless a key is configured
    # (DEV-CFG-08, DEV-SEC-12).
    vision_llm_base_url: str | None = None
    vision_llm_api_key: str | None = None
    vision_llm_model: str | None = None
    vision_llm_daily_call_cap: int = 50

    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://127.0.0.1:5173", "http://localhost:5173"]
    )

    @property
    def vision_llm_enabled(self) -> bool:
        """Whether the Vision LLM fallback may be used."""
        return bool(self.vision_llm_base_url and self.vision_llm_api_key)


@lru_cache
def get_settings() -> Settings:
    """Return the settings, built once per process."""
    return Settings()


settings = get_settings()
