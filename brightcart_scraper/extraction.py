from __future__ import annotations

import re
from datetime import UTC, datetime
from html.parser import HTMLParser
from urllib.parse import urlparse

from .models import ProductRecord


class ProductParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current_field: str | None = None
        self.fields: dict[str, str] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        field = values.get("data-field")
        if field:
            self.current_field = field

    def handle_endtag(self, tag: str) -> None:
        self.current_field = None

    def handle_data(self, data: str) -> None:
        if self.current_field:
            current = self.fields.get(self.current_field, "")
            self.fields[self.current_field] = f"{current} {data}".strip()


def normalize_price(raw: str | None) -> tuple[float | None, list[str]]:
    flags: list[str] = []
    if not raw:
        return None, ["missing_price"]
    match = re.search(r"([0-9]+(?:[.,][0-9]{1,2})?)", raw.replace(",", "."))
    if not match:
        return None, ["unparseable_price"]
    if "$" not in raw and "usd" not in raw.lower():
        flags.append("currency_inferred_usd")
    return float(match.group(1)), flags


def normalize_availability(raw: str | None) -> tuple[str, list[str]]:
    if not raw:
        return "unknown", ["missing_availability"]
    text = raw.strip().lower()
    if any(token in text for token in ["in stock", "available", "ships today"]):
        return "in_stock", []
    if any(token in text for token in ["out of stock", "sold out", "unavailable"]):
        return "out_of_stock", []
    if any(token in text for token in ["backorder", "preorder"]):
        return "backorder", []
    return "unknown", ["unmapped_availability"]


def normalize_promo(raw: str | None) -> tuple[str | None, list[str]]:
    if not raw or not raw.strip():
        return None, ["missing_promo_text"]
    return " ".join(raw.split()), []


class ProductExtractor:
    def extract(self, html: str, url: str, page_type: str, run_id: str, crawl_timestamp: str | None = None) -> ProductRecord:
        parser = ProductParser()
        parser.feed(html)
        fields = parser.fields
        price, price_flags = normalize_price(fields.get("price"))
        availability, availability_flags = normalize_availability(fields.get("availability"))
        promo_text, promo_flags = normalize_promo(fields.get("promoText"))
        title = " ".join((fields.get("title") or "").split())
        flags = price_flags + availability_flags + promo_flags
        if not title:
            title = "unknown_title"
            flags.append("missing_title")
        return ProductRecord(
            run_id=run_id,
            title=title,
            price=price,
            availability=availability,
            promo_text=promo_text,
            source_url=url,
            source_domain=urlparse(url).netloc,
            page_type=page_type,
            crawl_timestamp=crawl_timestamp or datetime.now(UTC).isoformat(),
            normalization_flags=flags,
        )
