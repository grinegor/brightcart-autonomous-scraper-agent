from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse, urlunparse


@dataclass
class ScopeConfig:
    allowed_domains: list[str]
    seed_urls: list[str]
    fields: list[str]
    crawl_rules: dict
    fixture_pages: dict[str, str]
    storage: dict

    @classmethod
    def from_file(cls, path: str | Path) -> "ScopeConfig":
        raw = json.loads(Path(path).read_text())
        return cls(
            allowed_domains=raw["allowedDomains"],
            seed_urls=raw["seedUrls"],
            fields=raw["fields"],
            crawl_rules=raw["crawlRules"],
            fixture_pages=raw.get("fixturePages", {}),
            storage=raw["storage"],
        )


class ScopeEnforcer:
    def __init__(self, config: ScopeConfig):
        self.config = config
        self.max_depth = int(config.crawl_rules.get("maxDepth", 2))
        self.exclude_patterns = config.crawl_rules.get("excludePatterns", [])

    def normalize_url(self, url: str, base_url: str | None = None) -> str:
        joined = urljoin(base_url, url) if base_url else url
        without_fragment = urldefrag(joined).url
        parsed = urlparse(without_fragment)
        path = parsed.path or "/"
        return urlunparse((parsed.scheme.lower(), parsed.netloc.lower(), path, "", parsed.query, ""))

    def is_allowed(self, url: str, depth: int) -> tuple[bool, str]:
        parsed = urlparse(url)
        if parsed.netloc not in self.config.allowed_domains:
            return False, "domain_not_allowed"
        if depth > self.max_depth:
            return False, "max_depth_exceeded"
        for pattern in self.exclude_patterns:
            if pattern in parsed.path:
                return False, f"excluded_pattern:{pattern}"
        return True, "allowed"

    def classify(self, url: str) -> str:
        parsed = urlparse(url)
        if "/product/" in parsed.path or "/p/" in parsed.path:
            return "detail"
        if "/category/" in parsed.path or "/collections/" in parsed.path:
            return "listing"
        return "unknown"
