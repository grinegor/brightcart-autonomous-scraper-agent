from __future__ import annotations

import argparse
import json
from pathlib import Path

from .runner import ScraperAgent
from .scope import ScopeConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="BrightCart autonomous scraper agent")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "validate"):
        command = subparsers.add_parser(name)
        command.add_argument("--config", default="config/target_scope.json")
        command.add_argument("--run-id", required=True)
        command.add_argument("--summary", default=None)
    show = subparsers.add_parser("show-scope")
    show.add_argument("--config", default="config/target_scope.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "show-scope":
        config = ScopeConfig.from_file(args.config)
        print(json.dumps({
            "allowedDomains": config.allowed_domains,
            "seedUrls": config.seed_urls,
            "fields": config.fields,
            "crawlRules": config.crawl_rules,
        }, indent=2, sort_keys=True))
        return 0
    agent = ScraperAgent(args.config)
    summary_path = args.summary or f"data/runs/{args.run_id}/summary.json"
    result = agent.write_summary(args.run_id, summary_path)
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0 if result.status in {"success", "partial_success"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
