"""Tool for extracting compact structured product data from fetched Apple pages."""

from __future__ import annotations

from strands import ToolContext, tool

from app.models import ExtractToolResult
from app.services.apple_site_service import AppleSiteService


def build_apple_extract_tool(site_service: AppleSiteService):
    """Create an extraction tool that reads HTML from request-local cache."""

    @tool(context=True)
    def apple_extract_tool(
        url: str,
        expected_product_name: str | None = None,
        tool_context: ToolContext | None = None,
    ) -> dict:
        """Extract normalized product information from an Apple India page.

        Args:
            url: Apple India page URL to extract from.
            expected_product_name: Optional hint from the search tool.
            tool_context: Strands tool context containing the invocation state.
        """

        assert tool_context is not None, "Tool context should always be provided."

        page_cache = tool_context.invocation_state.setdefault("page_cache", {})
        normalized_url = site_service.domain_guard.ensure_allowed(url)
        html = page_cache.get(normalized_url)

        # Extraction can fetch on demand to keep the tool resilient even if the
        # model skips the explicit fetch step, but the cached path is preferred.
        if html is None:
            fetch_result, html = site_service.fetch_page(normalized_url)
            page_cache[fetch_result.url] = html

            source_urls = tool_context.invocation_state.setdefault("source_urls", [])
            if fetch_result.url not in source_urls:
                source_urls.append(fetch_result.url)

        extracted_page = site_service.extract_page(
            url=normalized_url,
            html=html,
            expected_product_name=expected_product_name,
        )

        extracted_pages = tool_context.invocation_state.setdefault("extracted_pages", [])
        existing_urls = {page["url"] for page in extracted_pages}
        if extracted_page.url not in existing_urls:
            extracted_pages.append(extracted_page.model_dump())

        result = ExtractToolResult(
            extracted_page=extracted_page,
            source_urls=tool_context.invocation_state.get("source_urls", []),
        )
        return result.model_dump()

    return apple_extract_tool

