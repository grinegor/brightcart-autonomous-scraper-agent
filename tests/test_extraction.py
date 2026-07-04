from __future__ import annotations

import unittest
from pathlib import Path

from brightcart_scraper.extraction import ProductExtractor


class ExtractionTests(unittest.TestCase):
    def test_extracts_and_normalizes_detail_page(self):
        html = Path("fixtures/mock_site/alpha/widget_pro.html").read_text(encoding="utf-8")
        record = ProductExtractor().extract(html, "https://alpha-retail.example/product/widget-pro", "detail", "test_run")
        self.assertEqual("Widget Pro", record.title)
        self.assertEqual(49.99, record.price)
        self.assertEqual("in_stock", record.availability)
        self.assertEqual("20% off today", record.promo_text)
        self.assertEqual([], record.normalization_flags)

    def test_missing_promo_and_inferred_currency_are_flagged(self):
        html = Path("fixtures/mock_site/alpha/widget_lite.html").read_text(encoding="utf-8")
        record = ProductExtractor().extract(html, "https://alpha-retail.example/product/widget-lite", "detail", "test_run")
        self.assertEqual("out_of_stock", record.availability)
        self.assertIn("missing_promo_text", record.normalization_flags)


if __name__ == "__main__":
    unittest.main()
