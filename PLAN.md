# Plan

## Architecture

Build a dependency-light Python repository named `brightcart-scraper-agent`. The agent will run against public, approved target URLs and also include local mock HTML fixtures so validation is deterministic and does not crawl real third-party sites during tests. The system is a bounded autonomous agent:

- `config/target_scope.json` defines allowed domains, seed URLs, field schema, pagination rules, exclusions, maximum depth, retry limits, timeout limits, and storage paths.
- `brightcart_scraper.scope` enforces allowed domains, excluded paths, max depth, page type rules, and deterministic URL normalization.
- `brightcart_scraper.discovery` starts from seed URLs, classifies listing/detail pages, follows pagination and detail links, and records skipped out-of-scope URLs.
- `brightcart_scraper.fetcher` provides retry and timeout controls, including a fixture-backed fetcher for validation and a standard HTTP fetcher for public pages.
- `brightcart_scraper.extraction` parses listing/detail pages with `html.parser`, extracts product fields, normalizes price, availability, promotional text, source URL, page type, crawl timestamp, and normalization flags.
- `brightcart_scraper.storage` writes append-safe JSONL records partitioned by `run_id` and source domain, with duplicate detection by stable record key.
- `brightcart_scraper.runner` orchestrates discovery, extraction, storage, metrics, and failure states.
- `scripts/validate_run.py` runs end-to-end validation, schema checks, and repeat-run consistency checks.

## Chosen stack

- Python 3 standard library only for the agent core.
- `unittest` for tests.
- JSON and JSONL for configuration, validation outputs, and durable storage.
- No OpenAI API is required by this TaskLearn lesson.

## File tree

```text
.
├── .env.example
├── .gitignore
├── README.md
├── BUILD_REPORT.md
├── CHECK_REPORT.md
├── FINAL_SUBMISSION.md
├── TASKLEARN_FINAL_REPORT.md
├── PROMPT.md
├── PLAN.md
├── TASKLEARN_SOURCE.json
├── TASKLEARN_PAGE.html
├── brightcart_scraper/
│   ├── __init__.py
│   ├── cli.py
│   ├── discovery.py
│   ├── extraction.py
│   ├── fetcher.py
│   ├── models.py
│   ├── runner.py
│   ├── scope.py
│   └── storage.py
├── config/
│   └── target_scope.json
├── fixtures/
│   └── mock_site/
│       └── ...
├── scripts/
│   ├── secret_scan.py
│   └── validate_run.py
└── tests/
    ├── test_discovery.py
    ├── test_extraction.py
    └── test_runner_storage.py
```

## Implementation tasks

1. Create target-scope configuration for BrightCart Analytics with allowed domains, seed URLs, pagination URL patterns, excluded paths, maximum depth, schema fields, and fixture mappings.
2. Build fixture HTML for two approved public-style competitor domains, including listing pages, pagination, detail pages, unavailable products, missing promotional text, duplicate links, and out-of-scope links.
3. Implement scope enforcement, URL normalization, page classification, deterministic discovery, pagination following, and product-detail collection.
4. Implement extraction and normalization for title, price, availability, promo text, source URL, page type, crawl timestamp, source domain, run ID, and normalization flags.
5. Implement retries, timeout controls, duplicate detection, explicit failure states, and append-safe partitioned JSONL storage.
6. Add CLI commands for `run`, `validate`, and `show-scope`.
7. Add unit tests and end-to-end validation output.
8. Add README, reports, `.env.example`, `.gitignore`, and secret scanning.
9. If local validation passes, create a public GitHub repository under `grinegor` and submit the repository URL to TaskLearn.

## Validation commands

```bash
python3 -m compileall brightcart_scraper scripts tests
python3 -m unittest discover -s tests
python3 -m brightcart_scraper.cli show-scope --config config/target_scope.json
python3 -m brightcart_scraper.cli run --config config/target_scope.json --run-id validation_run
python3 scripts/validate_run.py --config config/target_scope.json --run-id validation_run_repeat
python3 scripts/secret_scan.py
```

## Deliverables

- Public GitHub URL in `FINAL_SUBMISSION.md`.
- Full scraper agent codebase, configuration, and validation assets.
- `CHECK_REPORT.md` with local command evidence.
- `TASKLEARN_FINAL_REPORT.md` with TaskLearn attempt status.
- `TASKLEARN_SUCCESS.md` only after TaskLearn accepts/closes the lesson.

## Risk notes

- The lesson is about autonomous scraping architecture, not crawling real competitors during validation. Deterministic fixtures reduce risk while keeping the code capable of public-page HTTP fetching.
- Scope enforcement must be fail-closed: unknown domains, excluded paths, excessive depth, account/cart/checkout pages, and non-product pages must not be crawled.
- Anti-bot handling must remain basic and compliant: retry, timeout, user-agent control, and explicit failure state only. Do not bypass CAPTCHA, login, payment, or security prompts.
- GitHub publication is required because TaskLearn requests `repo_url`; `.env` must remain ignored and untracked.

## GitHub publication policy

Publish only after all validation commands pass and `scripts/secret_scan.py` confirms there are no secret-looking values in tracked project files. Use a single public repository under `grinegor`, commit intentionally, and push with `/usr/bin/git` fallback if Homebrew Git hits the known `_curl_global_trace` error.

## TaskLearn submission plan

1. Publish the validated project to GitHub.
2. Open the TaskLearn task page in logged-in Chrome.
3. Click `Start Task` if visible.
4. Paste the public repo URL into the repository field.
5. Click `Add Repo` if present and wait for clone/attach confirmation.
6. Click `Submit Solution`.
7. Read TaskLearn evaluation for up to 5 minutes.
8. If not accepted and fewer than 3 attempts have been used, apply feedback, revalidate, push to the same repo, and resubmit the same URL.
