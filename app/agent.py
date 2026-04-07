"""Strands agent orchestration for Apple Product Buddy."""

from __future__ import annotations

from typing import Any

from strands import Agent

from app.config import AppConfig
from app.models import AskResponse, ExtractedPage
from app.prompts import APPLE_CONSULTANT_SYSTEM_PROMPT
from app.services.apple_site_service import AppleSiteService
from app.services.lm_studio_client import build_lm_studio_model
from app.tools.apple_extract_tool import build_apple_extract_tool
from app.tools.apple_fetch_tool import build_apple_fetch_tool
from app.tools.apple_search_tool import build_apple_search_tool


class AppleConsultantAgent:
    """Thin orchestration wrapper around Strands plus local Apple tools.

    The agent is kept stateless across requests in V1 so each API call has a
    clean conversation and a clean tool cache.
    """

    def __init__(self, config: AppConfig, site_service: AppleSiteService | None = None) -> None:
        self.config = config
        self.site_service = site_service or AppleSiteService(config)
        self.model = build_lm_studio_model(config)

    def ask(self, question: str) -> AskResponse:
        """Run one user question through the Strands agent."""

        invocation_state: dict[str, Any] = {
            "page_cache": {},
            "search_results": [],
            "fetch_results": [],
            "extracted_pages": [],
            "source_urls": [],
        }

        agent = Agent(
            model=self.model,
            system_prompt=APPLE_CONSULTANT_SYSTEM_PROMPT,
            tools=[
                build_apple_search_tool(self.site_service),
                build_apple_fetch_tool(self.site_service),
                build_apple_extract_tool(self.site_service),
            ],
            # We disable the default printing callback so the FastAPI server does
            # not stream agent internals into the terminal on every request.
            callback_handler=None,
        )

        response = agent(question, invocation_state=invocation_state)
        answer = str(response).strip()

        extracted_pages = [
            ExtractedPage.model_validate(page)
            for page in invocation_state.get("extracted_pages", [])
        ]
        source_urls = list(dict.fromkeys(invocation_state.get("source_urls", [])))

        notes: list[str] = []
        if not extracted_pages:
            notes.append("No Apple India page was extracted. The question may be outside the current V1 catalog.")

        return AskResponse(
            question=question,
            answer=answer,
            extracted_data=extracted_pages,
            source_urls=source_urls,
            notes=notes,
        )

