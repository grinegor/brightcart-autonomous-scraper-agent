from __future__ import annotations

import json
from pathlib import Path

from .discovery import DiscoveryEngine
from .extraction import ProductExtractor
from .fetcher import FetchError, FixtureFetcher
from .models import RunResult
from .scope import ScopeConfig, ScopeEnforcer
from .storage import JsonlStorage


class ScraperAgent:
    def __init__(self, config_path: str | Path, project_root: str | Path | None = None):
        self.config_path = Path(config_path)
        self.project_root = Path(project_root) if project_root else self.config_path.parent.parent
        self.config = ScopeConfig.from_file(self.config_path)
        self.scope = ScopeEnforcer(self.config)
        retries = int(self.config.crawl_rules.get("retryAttempts", 2))
        timeout = int(self.config.crawl_rules.get("timeoutSeconds", 8))
        self.fetcher = FixtureFetcher(self.config.fixture_pages, self.project_root, retries=retries, timeout_seconds=timeout)
        self.extractor = ProductExtractor()
        self.storage = JsonlStorage(self.project_root / self.config.storage["outputDir"])

    def run(self, run_id: str) -> RunResult:
        discovery = DiscoveryEngine(self.scope, self.fetcher)
        pages = discovery.discover()
        records = []
        failed_pages = list(discovery.failed_pages)
        for page in pages:
            if page.page_type != "detail":
                continue
            try:
                html = self.fetcher.fetch(page.url)
                records.append(self.extractor.extract(html, page.url, page.page_type, run_id))
            except FetchError as exc:
                failed_pages.append({"url": page.url, "reason": str(exc)})
        written, duplicates, partitions = self.storage.write_records(run_id, records)
        status = "success"
        if failed_pages and written:
            status = "partial_success"
        elif failed_pages and not written:
            status = "failed"
        return RunResult(
            run_id=run_id,
            discovered_pages=len(pages),
            detail_pages=sum(1 for page in pages if page.page_type == "detail"),
            records_extracted=len(records),
            records_written=written,
            duplicates_skipped=duplicates,
            skipped_pages=discovery.skipped_pages,
            failed_pages=failed_pages,
            storage_partitions=partitions,
            status=status,
        )

    def write_summary(self, run_id: str, path: str | Path) -> RunResult:
        result = self.run(run_id)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(result.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return result
