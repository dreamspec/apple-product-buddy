"""Tool for safely fetching Apple India pages and caching HTML in request state."""

from __future__ import annotations

from strands import ToolContext, tool

from app.services.apple_site_service import AppleSiteService


def build_apple_fetch_tool(site_service: AppleSiteService):
    """Create a fetch tool that keeps raw HTML inside request-local state."""

    @tool(context=True)
    def apple_fetch_tool(url: str, tool_context: ToolContext) -> dict:
        """Fetch one Apple India page and return compact metadata.

        Args:
            url: An Apple India URL returned by the search tool.
            tool_context: Strands tool context containing request-local state.
        """

        fetch_result, html = site_service.fetch_page(url)
        page_cache = tool_context.invocation_state.setdefault("page_cache", {})
        page_cache[fetch_result.url] = html

        source_urls = tool_context.invocation_state.setdefault("source_urls", [])
        if fetch_result.url not in source_urls:
            source_urls.append(fetch_result.url)

        tool_context.invocation_state.setdefault("fetch_results", []).append(fetch_result.model_dump())
        return fetch_result.model_dump()

    return apple_fetch_tool

