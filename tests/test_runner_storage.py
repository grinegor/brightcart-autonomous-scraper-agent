from __future__ import annotations

import shutil
import unittest
from pathlib import Path

from brightcart_scraper.runner import ScraperAgent


class RunnerStorageTests(unittest.TestCase):
    def setUp(self):
        shutil.rmtree("data/runs/test_run", ignore_errors=True)

    def test_agent_runs_end_to_end_with_partitioned_storage(self):
        result = ScraperAgent("config/target_scope.json").run("test_run")
        self.assertEqual("success", result.status)
        self.assertEqual(6, result.records_written)
        self.assertGreaterEqual(len(result.storage_partitions), 2)
        for partition in result.storage_partitions:
            self.assertTrue(Path(partition).exists())


if __name__ == "__main__":
    unittest.main()
