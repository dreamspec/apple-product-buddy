"""Restrict all outbound page access to Apple India URLs.

This is intentionally strict for V1. We only allow product/store pages that live
under apple.com/in so the agent cannot drift into arbitrary browsing behavior.
"""

from __future__ import annotations

from urllib.parse import urljoin, urlparse


class AppleIndiaDomainGuard:
    """Validate and normalize Apple India URLs."""

    _allowed_hosts = frozenset({"www.apple.com", "apple.com"})

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"

    def normalize(self, url: str) -> str:
        """Resolve relative URLs against the Apple India base URL."""

        return urljoin(self.base_url, url.strip())

    def is_allowed(self, url: str) -> bool:
        """Return True only for https Apple India paths under /in."""

        parsed = urlparse(self.normalize(url))
        if parsed.scheme != "https":
            return False
        if parsed.netloc not in self._allowed_hosts:
            return False
        return parsed.path == "/in" or parsed.path.startswith("/in/")

    def ensure_allowed(self, url: str) -> str:
        """Validate the URL and return its normalized version."""

        normalized = self.normalize(url)
        if not self.is_allowed(normalized):
            raise ValueError(f"Blocked non-Apple-India URL: {url}")
        return normalized

