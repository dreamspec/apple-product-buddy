"""FastAPI entrypoint for the Apple Product Buddy backend."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.agent import AppleConsultantAgent
from app.config import get_config
from app.models import AskRequest, AskResponse, HealthResponse
from app.utils.logging_utils import configure_logging, get_logger


configure_logging()
logger = get_logger(__name__)

config = get_config()
consultant_agent = AppleConsultantAgent(config)

app = FastAPI(
    title="Apple Product Buddy",
    version="0.1.0",
    description="Local Strands + LM Studio Apple India consultant.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(config.api_cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Simple health endpoint for local UI and debugging."""

    return HealthResponse(
        status="ok",
        lm_studio_base_url=config.lm_studio_base_url,
        lm_studio_model_name=config.lm_studio_model_name,
        apple_base_url=config.apple_base_url,
    )


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    """Run one Apple India product question through the local agent."""

    try:
        return consultant_agent.ask(request.question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - thin API wrapper
        logger.exception("Agent request failed")
        raise HTTPException(
            status_code=503,
            detail=f"Agent request failed. Check LM Studio and Apple page connectivity. Error: {exc}",
        ) from exc


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=config.app_host,
        port=config.app_port,
        reload=True,
    )

