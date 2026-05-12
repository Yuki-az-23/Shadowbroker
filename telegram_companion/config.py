from pydantic_settings import BaseSettings
from functools import lru_cache


class CompanionSettings(BaseSettings):
    telegram_bot_token: str = ""
    ollama_base_url: str = "http://localhost:11434"
    ollama_api_key: str = ""
    ollama_model: str = "kimi-k2.6:cloud"
    shadowbroker_url: str = "http://localhost:8000"
    admin_key: str = ""
    max_history_turns: int = 20
    request_timeout: float = 120.0

    model_config = {"env_file": ".env", "env_prefix": "COMPANION_"}


@lru_cache
def get_settings() -> CompanionSettings:
    return CompanionSettings()