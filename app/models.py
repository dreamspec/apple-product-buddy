"""Shared data models for API, tools, and parsing results."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class PageCandidate(BaseModel):
    """A curated Apple India page the agent is allowed to inspect."""

    product_name: str
    product_family: str
    url: str
    page_type: str
    rationale: str


class SearchToolResult(BaseModel):
    """Compact output from the page-selection tool."""

    query: str
    matched_products: list[str] = Field(default_factory=list)
    candidate_pages: list[PageCandidate] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class FetchResult(BaseModel):
    """Compact fetch metadata returned to the model instead of raw HTML."""

    url: str
    page_type: str
    title: str | None = None
    status_code: int
    content_length: int
    source_domain: str


class ProductInfo(BaseModel):
    """Normalized product data the model can reason over safely."""

    product_name: str
    product_family: str
    url: str
    visible_starting_price: str | None = None
    visible_configuration_options: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class ExtractedPage(BaseModel):
    """Structured result for one parsed Apple page."""

    url: str
    page_type: str
    page_title: str | None = None
    source_summary: str | None = None
    products: list[ProductInfo] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)


class ExtractToolResult(BaseModel):
    """Tool wrapper result for extraction of one page."""

    extracted_page: ExtractedPage
    source_urls: list[str] = Field(default_factory=list)


class AskRequest(BaseModel):
    """HTTP request body for asking the consultant a question."""

    question: str

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question must not be empty.")
        return cleaned


class AskResponse(BaseModel):
    """HTTP response returned to the frontend."""

    question: str
    answer: str
    extracted_data: list[ExtractedPage] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    """Simple health endpoint payload."""

    status: str
    lm_studio_base_url: str
    lm_studio_model_name: str
    apple_base_url: str

