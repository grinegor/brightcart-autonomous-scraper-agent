from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class CrawlPage:
    url: str
    depth: int
    page_type: str


@dataclass
class ProductRecord:
    run_id: str
    title: str
    price: float | None
    availability: str
    promo_text: str | None
    source_url: str
    source_domain: str
    page_type: str
    crawl_timestamp: str
    normalization_flags: list[str] = field(default_factory=list)

    @property
    def record_key(self) -> str:
        return f"{self.source_domain}|{self.source_url}|{self.title}".lower()

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["record_key"] = self.record_key
        return data


@dataclass
class RunResult:
    run_id: str
    discovered_pages: int
    detail_pages: int
    records_extracted: int
    records_written: int
    duplicates_skipped: int
    skipped_pages: list[dict[str, str]]
    failed_pages: list[dict[str, str]]
    storage_partitions: list[str]
    status: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
