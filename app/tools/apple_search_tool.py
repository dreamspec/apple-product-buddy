"""Tool for mapping a user question to curated Apple India page candidates."""

from __future__ import annotations

from strands import ToolContext, tool

from app.services.apple_site_service import AppleSiteService


def build_apple_search_tool(site_service: AppleSiteService):
    """Create a request-scoped search tool bound to the site service."""

    @tool(context=True)
    def apple_search_tool(query: str, tool_context: ToolContext) -> dict:
        """Find relevant Apple India pages for a product question.

        Args:
            query: The user's natural-language question or product intent.
            tool_context: Strands tool context containing the invocation state.
        """

        result = site_service.search_pages(query=query)
        tool_context.invocation_state.setdefault("search_results", []).append(result.model_dump())
        return result.model_dump()

    return apple_search_tool

