# BrightCart Autonomous Web Scraper Agent

This repository implements the TaskLearn project "Build an Autonomous Web Scraper Agent" for BrightCart Analytics.

The agent is designed as a bounded autonomous scraper. It discovers approved public-style competitor pages, extracts normalized product data, handles pagination and duplicate links, records skipped or failed pages, and stores results in append-safe JSONL partitions by run and source domain.

## What is in scope

- Public pages on the configured allowed domains.
- Seed URLs, listing pages, pagination links, and product detail pages defined in `config/target_scope.json`.
- Product fields: title, price, availability, promotional text, source URL, page type, crawl timestamp, source domain, run ID, and normalization flags.

## What is out of scope

- Login, account, cart, checkout, admin, payment, CAPTCHA, OTP, or security-gated pages.
- Crawling domains not listed in `allowedDomains`.
- Bypassing anti-bot systems. The implementation uses only basic compliant controls: user-agent, timeout, retry, and explicit failure states.

## Run locally

```bash
python3 -m brightcart_scraper.cli show-scope --config config/target_scope.json
python3 -m brightcart_scraper.cli run --config config/target_scope.json --run-id local_run
python3 scripts/validate_run.py --config config/target_scope.json --run-id validation_run
```

Outputs are written under `data/runs/<run_id>/<source_domain>/products.jsonl`. Runtime output is ignored by git.

## Validate

```bash
python3 -m compileall brightcart_scraper scripts tests
python3 -m unittest discover -s tests
python3 scripts/validate_run.py --config config/target_scope.json --run-id validation_run
python3 scripts/secret_scan.py
```

The validation uses fixture-backed mock public pages so the same discovery, extraction, storage, and repeatability behavior can be verified without crawling real third-party sites.
