from __future__ import annotations

import json
from pathlib import Path

from .models import ProductRecord


class JsonlStorage:
    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)

    def write_records(self, run_id: str, records: list[ProductRecord]) -> tuple[int, int, list[str]]:
        seen: set[str] = set()
        written = 0
        duplicates = 0
        partitions: set[str] = set()
        for record in records:
            if record.record_key in seen:
                duplicates += 1
                continue
            seen.add(record.record_key)
            partition = self.output_dir / run_id / record.source_domain
            partition.mkdir(parents=True, exist_ok=True)
            target = partition / "products.jsonl"
            with target.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record.to_dict(), sort_keys=True) + "\n")
            written += 1
            partitions.add(str(target))
        return written, duplicates, sorted(partitions)
