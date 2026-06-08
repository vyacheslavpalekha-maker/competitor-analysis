from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
PLACEHOLDER_KEYS = {"sk-your-openai-api-key-here", "your-api-key", ""}


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_text_model: str = "gpt-4o-mini"
    openai_vision_model: str = "gpt-4o"
    history_file: str = "history.json"
    history_max_entries: int = 10
    selenium_headless: bool = False
    selenium_timeout: int = 60
    selenium_wait_after_load_ms: int = 3000
    selenium_use_undetected: bool = False
    chrome_binary_path: str = ""

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def is_openai_configured(self) -> bool:
        return self.openai_api_key.strip() not in PLACEHOLDER_KEYS


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()


def reload_settings() -> Settings:
    get_settings.cache_clear()
    return get_settings()
