from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brightcart_scraper.runner import ScraperAgent

REQUIRED_FIELDS = {
    "run_id",
    "title",
    "price",
    "availability",
    "promo_text",
    "source_url",
    "source_domain",
    "page_type",
    "crawl_timestamp",
    "normalization_flags",
    "record_key",
}


def read_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            records.append(json.loads(line))
    return records


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/target_scope.json")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--summary", default="validation_results.json")
    args = parser.parse_args()

    agent = ScraperAgent(args.config)
    result = agent.write_summary(args.run_id, f"data/runs/{args.run_id}/summary.json")
    records = []
    for partition in result.storage_partitions:
        records.extend(read_jsonl(Path(partition)))

    errors = []
    if result.status != "success":
        errors.append(f"run_status_not_success:{result.status}")
    if result.records_written != 6:
        errors.append(f"expected_6_records_got_{result.records_written}")
    keys = [record["record_key"] for record in records]
    if len(keys) != len(set(keys)):
        errors.append("duplicate_record_keys")
    for record in records:
        missing = sorted(REQUIRED_FIELDS - set(record))
        if missing:
            errors.append(f"missing_fields:{record.get('source_url')}:{missing}")
        if record["page_type"] != "detail":
            errors.append(f"unexpected_page_type:{record['source_url']}")
    summary = {
        "discovery": "pass" if result.detail_pages == 6 else "fail",
        "extraction": "pass" if result.records_extracted == 6 else "fail",
        "storage": "pass" if result.records_written == 6 else "fail",
        "schema_conformance": "pass" if not errors else "fail",
        "duplicate_rate": 0 if len(keys) == len(set(keys)) else "nonzero",
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "run_result": result.to_dict(),
    }
    Path(args.summary).write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
