"""HTML parsing helpers shared by Apple page extraction code.

The goal here is not to build a perfect Apple scraper. These helpers focus on
small, explainable extraction steps that work well with a curated set of pages.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import json
import re
from typing import Any

from bs4 import BeautifulSoup


_WHITESPACE_RE = re.compile(r"\s+")


def clean_text(value: str) -> str:
    """Collapse whitespace and normalize a few common typography variants."""

    cleaned = (
        value.replace("\xa0", " ")
        .replace("″", '"')
        .replace("”", '"')
        .replace("“", '"')
        .replace("’", "'")
    )
    return _WHITESPACE_RE.sub(" ", cleaned).strip()


def strip_html(fragment: str) -> str:
    """Convert a small HTML fragment into plain text."""

    return clean_text(BeautifulSoup(fragment, "html.parser").get_text(" ", strip=True))


def extract_title(soup: BeautifulSoup) -> str | None:
    """Return the best available page title."""

    if soup.title and soup.title.string:
        return clean_text(soup.title.string)

    meta_title = soup.find("meta", attrs={"property": "og:title"})
    if meta_title and meta_title.get("content"):
        return clean_text(meta_title["content"])

    return None


def extract_json_ld_blocks(soup: BeautifulSoup) -> list[dict[str, Any]]:
    """Parse JSON-LD blocks from a page, skipping malformed content quietly."""

    blocks: list[dict[str, Any]] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = script.string or script.get_text()
        if not raw:
            continue

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            continue

        if isinstance(parsed, dict):
            blocks.append(parsed)
        elif isinstance(parsed, list):
            blocks.extend(item for item in parsed if isinstance(item, dict))

    return blocks


def extract_js_object(source: str, marker: str) -> dict[str, Any] | None:
    """Extract a JSON-like object that appears after a marker in inline JS.

    Apple buy pages embed useful configuration metadata in inline JavaScript.
    This helper intentionally does a small amount of brace matching instead of
    introducing a heavier JavaScript parser for V1.
    """

    marker_index = source.find(marker)
    if marker_index == -1:
        return None

    start = source.find("{", marker_index)
    if start == -1:
        return None

    depth = 0
    in_string = False
    escape = False
    quote_char = ""

    for index in range(start, len(source)):
        char = source[index]

        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote_char:
                in_string = False
            continue

        if char in {'"', "'"}:
            in_string = True
            quote_char = char
            continue

        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                candidate = source[start : index + 1]
                try:
                    return json.loads(candidate)
                except json.JSONDecodeError:
                    return None

    return None


def dedupe_preserve_order(items: list[str]) -> list[str]:
    """Remove duplicates without reordering the original list."""

    seen: set[str] = set()
    deduped: list[str] = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        deduped.append(item)
    return deduped


def format_inr_amount(amount: Any) -> str | None:
    """Format a numeric INR amount with Indian-style grouping."""

    try:
        value = Decimal(str(amount)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return None

    sign = "-" if value < 0 else ""
    value = abs(value)
    integer_part, decimal_part = f"{value:.2f}".split(".")

    if len(integer_part) > 3:
        head = integer_part[:-3]
        tail = integer_part[-3:]
        head_groups: list[str] = []
        while len(head) > 2:
            head_groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            head_groups.insert(0, head)
        grouped_integer = ",".join(head_groups + [tail])
    else:
        grouped_integer = integer_part

    return f"{sign}₹{grouped_integer}.{decimal_part}"

