from __future__ import annotations

import unittest

from brightcart_scraper.discovery import DiscoveryEngine
from brightcart_scraper.fetcher import FixtureFetcher
from brightcart_scraper.scope import ScopeConfig, ScopeEnforcer


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = ScopeConfig.from_file("config/target_scope.json")
        self.scope = ScopeEnforcer(self.config)
        self.fetcher = FixtureFetcher(self.config.fixture_pages, ".")

    def test_discovers_listing_and_detail_pages_inside_scope(self):
        engine = DiscoveryEngine(self.scope, self.fetcher)
        pages = engine.discover()
        detail_urls = {page.url for page in pages if page.page_type == "detail"}
        self.assertEqual(6, len(detail_urls))
        self.assertIn("https://alpha-retail.example/product/widget-pro", detail_urls)
        self.assertIn("https://beta-market.example/p/sensor-pack", detail_urls)

    def test_skips_out_of_scope_domains_and_exclusions(self):
        engine = DiscoveryEngine(self.scope, self.fetcher)
        engine.discover()
        reasons = {item["reason"] for item in engine.skipped_pages}
        self.assertIn("domain_not_allowed", reasons)


if __name__ == "__main__":
    unittest.main()
