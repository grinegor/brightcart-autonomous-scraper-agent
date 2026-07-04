from __future__ import annotations

from collections import deque
from html.parser import HTMLParser

from .fetcher import FetchError
from .models import CrawlPage
from .scope import ScopeEnforcer


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        values = dict(attrs)
        href = values.get("href")
        if href:
            self.links.append((href, values.get("data-role") or "link"))


class DiscoveryEngine:
    def __init__(self, scope: ScopeEnforcer, fetcher):
        self.scope = scope
        self.fetcher = fetcher
        self.skipped_pages: list[dict[str, str]] = []
        self.failed_pages: list[dict[str, str]] = []

    def discover(self) -> list[CrawlPage]:
        queue: deque[CrawlPage] = deque(
            CrawlPage(self.scope.normalize_url(url), 0, self.scope.classify(url))
            for url in self.scope.config.seed_urls
        )
        visited: set[str] = set()
        discovered: list[CrawlPage] = []

        while queue:
            page = queue.popleft()
            if page.url in visited:
                continue
            visited.add(page.url)
            allowed, reason = self.scope.is_allowed(page.url, page.depth)
            if not allowed:
                self.skipped_pages.append({"url": page.url, "reason": reason})
                continue
            page = CrawlPage(page.url, page.depth, self.scope.classify(page.url))
            discovered.append(page)
            if page.page_type != "listing":
                continue
            try:
                html = self.fetcher.fetch(page.url)
            except FetchError as exc:
                self.failed_pages.append({"url": page.url, "reason": str(exc)})
                continue
            parser = LinkParser()
            parser.feed(html)
            for href, role in parser.links:
                if role not in {"product", "next", "listing"}:
                    continue
                normalized = self.scope.normalize_url(href, page.url)
                next_depth = page.depth + (1 if role != "next" else 0)
                allowed, reason = self.scope.is_allowed(normalized, next_depth)
                if not allowed:
                    self.skipped_pages.append({"url": normalized, "reason": reason})
                    continue
                if normalized not in visited:
                    queue.append(CrawlPage(normalized, next_depth, self.scope.classify(normalized)))

        return discovered
