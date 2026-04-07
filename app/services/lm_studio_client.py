"""LM Studio model provider wiring for Strands.

Strands exposes an OpenAI-compatible model provider, which makes LM Studio a
good fit for a local, simple V1 without custom transport code.
"""

from __future__ import annotations

from strands.models.openai import OpenAIModel

from app.config import AppConfig


def build_lm_studio_model(config: AppConfig) -> OpenAIModel:
    """Create a Strands model that talks to LM Studio's local server."""

    return OpenAIModel(
        client_args={
            "api_key": config.lm_studio_api_key,
            "base_url": config.lm_studio_base_url,
        },
        model_id=config.lm_studio_model_name,
        params={
            "temperature": config.agent_temperature,
            "max_tokens": config.agent_max_tokens,
        },
    )

