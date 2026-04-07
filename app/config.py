"""Application configuration helpers.

This module keeps runtime settings in one place so the V1 project stays easy to
understand and easy to extend as we add caching, retries, or deployment config.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    """Typed runtime configuration loaded from environment variables."""

    app_host: str
    app_port: int
    lm_studio_base_url: str
    lm_studio_model_name: str
    lm_studio_api_key: str
    request_timeout_seconds: float
    apple_base_url: str
    api_cors_origins: tuple[str, ...]
    agent_temperature: float
    agent_max_tokens: int
    user_agent: str

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Build config from environment variables with safe V1 defaults."""

        cors_origins = tuple(
            origin.strip()
            for origin in os.getenv(
                "API_CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173",
            ).split(",")
            if origin.strip()
        )

        return cls(
            app_host=os.getenv("APP_HOST", "127.0.0.1"),
            app_port=int(os.getenv("APP_PORT", "8000")),
            lm_studio_base_url=os.getenv("LM_STUDIO_BASE_URL", "http://127.0.0.1:1234/v1").rstrip("/"),
            lm_studio_model_name=os.getenv("LM_STUDIO_MODEL_NAME", "qwen3-8b-4bit-mlx"),
            lm_studio_api_key=os.getenv("LM_STUDIO_API_KEY", "lm-studio"),
            request_timeout_seconds=float(os.getenv("REQUEST_TIMEOUT_SECONDS", "20")),
            apple_base_url=os.getenv("APPLE_BASE_URL", "https://www.apple.com/in/"),
            api_cors_origins=cors_origins,
            agent_temperature=float(os.getenv("AGENT_TEMPERATURE", "0.1")),
            agent_max_tokens=int(os.getenv("AGENT_MAX_TOKENS", "900")),
            user_agent=os.getenv(
                "USER_AGENT",
                "AppleProductBuddy/0.1 (+https://www.apple.com/in/; local prototype)",
            ),
        )


@lru_cache(maxsize=1)
def get_config() -> AppConfig:
    """Return a cached config instance for the process lifetime."""

    return AppConfig.from_env()

