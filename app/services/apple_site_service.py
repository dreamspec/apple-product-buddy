"""Apple India page selection, fetching, and extraction logic.

V1 is deliberately narrow:
- no crawler
- no browser automation
- no whole-site discovery
- only curated Apple India buy pages that expose pricing/configuration signals
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any
from urllib.parse import urlparse

from bs4 import BeautifulSoup
import requests

from app.config import AppConfig
from app.models import ExtractedPage, FetchResult, PageCandidate, ProductInfo, SearchToolResult
from app.utils.domain_guard import AppleIndiaDomainGuard
from app.utils.html_helpers import (
    clean_text,
    dedupe_preserve_order,
    extract_js_object,
    extract_json_ld_blocks,
    extract_title,
    format_inr_amount,
    strip_html,
)
from app.utils.logging_utils import get_logger


logger = get_logger(__name__)


@dataclass(frozen=True)
class CatalogEntry:
    """A small, explicit V1 catalog of allowed Apple India source pages."""

    product_name: str
    product_family: str
    keywords: tuple[str, ...]
    buy_page_url: str
    rationale: str


CATALOG: tuple[CatalogEntry, ...] = (
    CatalogEntry(
        product_name="MacBook Air",
        product_family="Mac",
        keywords=("macbook air", "macbookair", "air laptop"),
        buy_page_url="https://www.apple.com/in/shop/buy-mac/macbook-air",
        rationale="Apple India buy page exposes starting price plus visible size, memory, storage, and colour choices.",
    ),
    CatalogEntry(
        product_name="Mac Studio",
        product_family="Mac",
        keywords=("mac studio", "macstudio"),
        buy_page_url="https://www.apple.com/in/shop/buy-mac/mac-studio",
        rationale="Apple India buy page exposes starting price and visible base model configurations.",
    ),
)


class AppleSiteService:
    """Own the safe interaction surface with Apple India pages."""

    def __init__(
        self,
        config: AppConfig,
        session: requests.Session | None = None,
        domain_guard: AppleIndiaDomainGuard | None = None,
    ) -> None:
        self.config = config
        self.domain_guard = domain_guard or AppleIndiaDomainGuard(config.apple_base_url)
        self.session = session or requests.Session()
        self.session.headers.update(
            {
                "User-Agent": config.user_agent,
                "Accept-Language": "en-IN,en;q=0.9",
            }
        )

    def search_pages(self, query: str, max_results: int = 2) -> SearchToolResult:
        """Map a user query to a curated set of Apple India pages.

        This keeps V1 predictable and prevents the agent from turning into a
        general web browser.
        """

        normalized_query = query.casefold()
        scored_entries: list[tuple[int, CatalogEntry]] = []

        for entry in CATALOG:
            score = 0
            for keyword in entry.keywords:
                if keyword in normalized_query:
                    score += max(1, len(keyword.split()))
            if score:
                scored_entries.append((score, entry))

        scored_entries.sort(key=lambda item: item[0], reverse=True)

        candidates: list[PageCandidate] = []
        matched_products: list[str] = []
        notes: list[str] = []

        for _, entry in scored_entries[:max_results]:
            matched_products.append(entry.product_name)
            candidates.append(
                PageCandidate(
                    product_name=entry.product_name,
                    product_family=entry.product_family,
                    url=entry.buy_page_url,
                    page_type="buy",
                    rationale=entry.rationale,
                )
            )

        if not candidates:
            notes.append(
                "V1 only supports a small curated Apple India catalog. Currently supported pages: MacBook Air and Mac Studio buy pages."
            )

        return SearchToolResult(
            query=query,
            matched_products=matched_products,
            candidate_pages=candidates,
            notes=notes,
        )

    def fetch_page(self, url: str) -> tuple[FetchResult, str]:
        """Fetch a validated Apple India page and return HTML plus metadata."""

        normalized_url = self.domain_guard.ensure_allowed(url)
        response = self.session.get(
            normalized_url,
            timeout=self.config.request_timeout_seconds,
        )
        response.raise_for_status()

        html = response.text
        title = self._extract_title_from_html(html)
        fetch_result = FetchResult(
            url=normalized_url,
            page_type=self.detect_page_type(normalized_url),
            title=title,
            status_code=response.status_code,
            content_length=len(html),
            source_domain=urlparse(normalized_url).netloc,
        )

        logger.info("Fetched Apple India page: %s", normalized_url)
        return fetch_result, html

    def extract_page(self, url: str, html: str, expected_product_name: str | None = None) -> ExtractedPage:
        """Extract compact, model-friendly information from an Apple page."""

        normalized_url = self.domain_guard.ensure_allowed(url)
        page_type = self.detect_page_type(normalized_url)
        soup = BeautifulSoup(html, "html.parser")
        page_title = extract_title(soup)

        if page_type == "buy":
            product = self._extract_buy_page_product(
                url=normalized_url,
                html=html,
                soup=soup,
                expected_product_name=expected_product_name,
            )
            missing_fields = self._collect_missing_fields(product)
            return ExtractedPage(
                url=normalized_url,
                page_type=page_type,
                page_title=page_title,
                source_summary=(
                    "Extracted from Apple India buy-page JSON-LD pricing, visible noscript model text, and inline selection metadata."
                ),
                products=[product],
                missing_fields=missing_fields,
            )

        # Generic fallback is intentionally conservative. V1 should answer from
        # buy pages when it needs pricing/configuration details.
        fallback_product = self._extract_generic_product(url=normalized_url, soup=soup, expected_product_name=expected_product_name)
        missing_fields = self._collect_missing_fields(fallback_product)
        return ExtractedPage(
            url=normalized_url,
            page_type=page_type,
            page_title=page_title,
            source_summary="Generic fallback extraction from Apple India page metadata.",
            products=[fallback_product],
            missing_fields=missing_fields,
        )

    def detect_page_type(self, url: str) -> str:
        """Classify a page so the extractor can stay simple and explicit."""

        parsed = urlparse(url)
        if "/shop/buy-" in parsed.path:
            return "buy"
        if parsed.path.count("/") <= 3:
            return "landing"
        return "unknown"

    def _extract_title_from_html(self, html: str) -> str | None:
        soup = BeautifulSoup(html, "html.parser")
        return extract_title(soup)

    def _extract_buy_page_product(
        self,
        url: str,
        html: str,
        soup: BeautifulSoup,
        expected_product_name: str | None = None,
    ) -> ProductInfo:
        """Extract a single normalized product summary from an Apple buy page."""

        product_name = expected_product_name or self._extract_product_name_from_json_ld(soup) or "Unknown Apple Product"
        product_family = self._infer_product_family(product_name)
        starting_price = self._extract_starting_price_from_json_ld(soup)

        product_selection_data = extract_js_object(html, "productSelectionData:")
        detail_lines = self._extract_visible_model_details(soup)

        configuration_options = dedupe_preserve_order(
            self._summarize_detail_lines(detail_lines) + self._extract_config_summaries(product_selection_data)
        )

        notes = []
        if detail_lines:
            notes.append(f"Apple India visibly lists {len(detail_lines)} preconfigured model entries on this buy page.")
        if not starting_price:
            notes.append("Starting price was not clearly available in JSON-LD pricing metadata.")

        return ProductInfo(
            product_name=product_name,
            product_family=product_family,
            url=url,
            visible_starting_price=starting_price,
            visible_configuration_options=configuration_options[:12],
            notes=notes,
        )

    def _extract_generic_product(
        self,
        url: str,
        soup: BeautifulSoup,
        expected_product_name: str | None = None,
    ) -> ProductInfo:
        """Fallback extraction for unsupported Apple page types."""

        product_name = expected_product_name or self._extract_product_name_from_json_ld(soup) or extract_title(soup) or "Unknown Apple Product"
        return ProductInfo(
            product_name=product_name,
            product_family=self._infer_product_family(product_name),
            url=url,
            visible_starting_price=self._extract_starting_price_from_json_ld(soup),
            visible_configuration_options=[],
            notes=["Fallback extraction was used because this page is outside the curated V1 buy-page flow."],
        )

    def _extract_product_name_from_json_ld(self, soup: BeautifulSoup) -> str | None:
        """Read the primary product name from JSON-LD metadata when present."""

        for block in extract_json_ld_blocks(soup):
            if block.get("@type") != "Product":
                continue
            name = block.get("name")
            if isinstance(name, str):
                return clean_text(name)
        return None

    def _extract_starting_price_from_json_ld(self, soup: BeautifulSoup) -> str | None:
        """Prefer Apple's AggregateOffer lowPrice because it is compact and explicit."""

        for block in extract_json_ld_blocks(soup):
            if block.get("@type") != "Product":
                continue

            offers = block.get("offers")
            if isinstance(offers, list) and offers:
                first_offer = offers[0]
            else:
                first_offer = offers

            if not isinstance(first_offer, dict):
                continue

            low_price = first_offer.get("lowPrice")
            exact_price = first_offer.get("price")
            return format_inr_amount(low_price if low_price is not None else exact_price)

        return None

    def _extract_visible_model_details(self, soup: BeautifulSoup) -> list[str]:
        """Pull the visible noscript configuration lines from Apple buy pages."""

        detail_lines: list[str] = []
        for detail in soup.select("div.details"):
            text = clean_text(detail.get_text(" ", strip=True))
            if text:
                detail_lines.append(text)
        return dedupe_preserve_order(detail_lines)

    def _extract_config_summaries(self, selection_data: dict[str, Any] | None) -> list[str]:
        """Summarize visible option groups from Apple buy-page metadata."""

        if not selection_data:
            return []

        summaries: list[str] = []
        config_display_values = selection_data.get("configDisplayValues", {})

        for section_group_name in ("mainSections", "configSections"):
            for section in selection_data.get(section_group_name, []):
                form_field_name = section.get("formFieldName")
                if not form_field_name:
                    continue

                header_text = strip_html(section.get("header", "")) or form_field_name

                # Apple stores some options directly under the form-field key and
                # some inside configDisplayValues. We check both to keep V1 small.
                raw_options = selection_data.get(form_field_name) or config_display_values.get(form_field_name)
                option_labels = self._extract_option_labels(raw_options)

                if option_labels:
                    summaries.append(f"{header_text}: {', '.join(option_labels[:6])}")

        return dedupe_preserve_order(summaries)

    def _extract_option_labels(self, raw_options: Any) -> list[str]:
        """Convert Apple option metadata into readable labels."""

        if not isinstance(raw_options, dict):
            return []

        variant_order = raw_options.get("variantOrder", [])
        option_labels: list[str] = []

        for key in variant_order:
            option_value = raw_options.get(key, {})
            if not isinstance(option_value, dict):
                continue
            header = option_value.get("header")
            if not isinstance(header, str):
                continue
            label = strip_html(header)
            if label:
                option_labels.append(label)

        return dedupe_preserve_order(option_labels)

    def _summarize_detail_lines(self, detail_lines: list[str]) -> list[str]:
        """Turn a noisy list of visible variants into compact summaries.

        For small lists we keep the exact lines because that is already compact.
        For large lists we aggregate the visible dimensions so the LLM receives
        grounded context without dozens of near-duplicate entries.
        """

        if not detail_lines:
            return []

        if len(detail_lines) <= 6:
            return [f"Visible base model: {line}" for line in detail_lines]

        sizes = self._sort_size_values(self._collect_sorted_values(detail_lines, self._extract_sizes))
        chips = self._collect_sorted_values(detail_lines, self._extract_chip_names)
        cpu_gpu_pairs = self._collect_sorted_values(detail_lines, self._extract_cpu_gpu_pairs)
        colors = self._sort_color_values(self._collect_sorted_values(detail_lines, self._extract_colors))
        memory_options = self._sort_capacity_values(self._collect_sorted_values(detail_lines, self._extract_memory_values))
        storage_options = self._sort_capacity_values(self._collect_sorted_values(detail_lines, self._extract_storage_values))

        summaries: list[str] = []
        if sizes:
            summaries.append(f"Visible sizes: {', '.join(sizes)}")
        if chips:
            summaries.append(f"Visible chip options: {', '.join(chips)}")
        if cpu_gpu_pairs:
            summaries.append(f"Visible CPU/GPU combinations: {', '.join(cpu_gpu_pairs)}")
        if colors:
            summaries.append(f"Visible colours: {', '.join(colors)}")
        if memory_options:
            summaries.append(f"Visible preconfigured memory: {', '.join(memory_options)}")
        if storage_options:
            summaries.append(f"Visible preconfigured storage: {', '.join(storage_options)}")

        return summaries

    def _collect_sorted_values(self, detail_lines: list[str], extractor: Any) -> list[str]:
        values: list[str] = []
        for line in detail_lines:
            values.extend(extractor(line))
        return dedupe_preserve_order(values)

    def _extract_sizes(self, line: str) -> list[str]:
        matches = re.findall(r"\b\d{2}[\"″]|\b\d[\"″]", line)
        return dedupe_preserve_order([match.replace("″", '"') for match in matches])

    def _extract_chip_names(self, line: str) -> list[str]:
        return dedupe_preserve_order(re.findall(r"M\d(?:\s+[A-Za-z]+)?\s+Chip", line))

    def _extract_cpu_gpu_pairs(self, line: str) -> list[str]:
        cpu_match = re.search(r"\d+-core\s*CPU", line)
        gpu_match = re.search(r"\d+-core\s*GPU", line)
        if cpu_match and gpu_match:
            return [f"{cpu_match.group(0)} / {gpu_match.group(0)}"]
        return []

    def _extract_colors(self, line: str) -> list[str]:
        colors = ("Midnight", "Silver", "Sky Blue", "Starlight", "Space Gray")
        return [color for color in colors if color in line]

    def _extract_memory_values(self, line: str) -> list[str]:
        return dedupe_preserve_order(re.findall(r"\b\d+GB\b(?=\s+memory)", line))

    def _extract_storage_values(self, line: str) -> list[str]:
        return dedupe_preserve_order(re.findall(r"\b(?:\d+GB|\d+TB)\b(?=\s+storage)", line))

    def _sort_size_values(self, values: list[str]) -> list[str]:
        return sorted(
            values,
            key=lambda value: int(re.search(r"\d+", value).group(0)) if re.search(r"\d+", value) else 0,
        )

    def _sort_color_values(self, values: list[str]) -> list[str]:
        order = {
            "Midnight": 0,
            "Silver": 1,
            "Sky Blue": 2,
            "Starlight": 3,
            "Space Gray": 4,
        }
        return sorted(values, key=lambda value: order.get(value, 999))

    def _sort_capacity_values(self, values: list[str]) -> list[str]:
        def capacity_key(value: str) -> int:
            match = re.search(r"(\d+)(GB|TB)", value)
            if not match:
                return 0

            amount = int(match.group(1))
            unit = match.group(2)
            return amount * 1024 if unit == "TB" else amount

        return sorted(values, key=capacity_key)

    def _infer_product_family(self, product_name: str) -> str:
        if "Mac" in product_name:
            return "Mac"
        return "Apple Product"

    def _collect_missing_fields(self, product: ProductInfo) -> list[str]:
        missing: list[str] = []
        if not product.visible_starting_price:
            missing.append("visible_starting_price")
        if not product.visible_configuration_options:
            missing.append("visible_configuration_options")
        return missing
