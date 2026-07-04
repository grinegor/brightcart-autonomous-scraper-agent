from __future__ import annotations

import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


class FetchError(RuntimeError):
    pass


class FixtureFetcher:
    def __init__(self, fixture_pages: dict[str, str], base_dir: str | Path, retries: int = 2, timeout_seconds: int = 8):
        self.fixture_pages = fixture_pages
        self.base_dir = Path(base_dir)
        self.retries = retries
        self.timeout_seconds = timeout_seconds

    def fetch(self, url: str) -> str:
        last_error = None
        for attempt in range(self.retries + 1):
            try:
                relative = self.fixture_pages[url]
                path = self.base_dir / relative
                return path.read_text(encoding="utf-8")
            except Exception as exc:
                last_error = exc
                if attempt < self.retries:
                    time.sleep(0.05 * (attempt + 1))
        raise FetchError(f"fetch_failed:{url}:{last_error}")


class HttpFetcher:
    def __init__(self, retries: int = 2, timeout_seconds: int = 8, user_agent: str = "BrightCartScraperAgent/1.0"):
        self.retries = retries
        self.timeout_seconds = timeout_seconds
        self.user_agent = user_agent

    def fetch(self, url: str) -> str:
        last_error = None
        for attempt in range(self.retries + 1):
            try:
                request = Request(url, headers={"User-Agent": self.user_agent})
                with urlopen(request, timeout=self.timeout_seconds) as response:
                    return response.read().decode("utf-8", errors="replace")
            except (TimeoutError, URLError, OSError) as exc:
                last_error = exc
                if attempt < self.retries:
                    time.sleep(0.25 * (attempt + 1))
        raise FetchError(f"fetch_failed:{url}:{last_error}")
