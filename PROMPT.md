# Build an Autonomous Web Scraper Agent

## Scenario

BrightCart Analytics is launching a price-monitoring service for mid-market e-commerce brands that need daily visibility into competitor listings, stock status, and promotional changes. Your team has been asked to build an autonomous web scraper agent that can continuously collect product data from a defined set of public retail pages, normalize the output, and keep running with minimal oversight. The primary audience is BrightCart's internal data operations team, who will use the scraped feed to power alerting and reporting for their clients.

## Your role

You are the senior backend and data engineering owner for a bounded autonomous scraping system. Build a repository that demonstrates deterministic target discovery, structured extraction, resilience controls, durable storage, and repeatable validation for BrightCart Analytics' approved public competitor pages.

## Task steps with checklists and deliverables

### 1. Define Scrape Targets

Goal: Establish the exact pages, fields, and crawl boundaries for BrightCart Analytics.

Checklist:

- Define the allowed domains and seed URL patterns for BrightCart Analytics' competitor pages.
- Specify the exact product attributes to extract, including price, title, availability, and promotional text.
- Set explicit crawl boundaries for pagination, exclusions, and maximum depth.

Deliverables:

- Target scope configuration
- Field extraction schema
- Crawl boundary rules

Preserve the example shape:

```yaml
allowedDomains:
  - example-competitor.com
seedUrls:
  - https://example-competitor.com/category/widgets
fields:
  - title
  - price
  - availability
  - promoText
crawlRules:
  maxDepth: 2
  excludePatterns:
    - /account/
    - /cart/
```

### 2. Build Discovery Logic

Goal: Implement autonomous page discovery and navigation across BrightCart Analytics' target sites.

Checklist:

- Support navigation from seed URLs to listing pages and product detail pages.
- Handle pagination and repeated site structures in a deterministic way.
- Prevent traversal beyond the approved BrightCart Analytics crawl scope.

Deliverables:

- Discovery workflow
- Navigation rules
- Scope enforcement logic

### 3. Implement Extraction Pipeline

Goal: Extract and normalize BrightCart Analytics product data into a structured format.

Checklist:

- Extract the required product fields from listing and detail pages.
- Normalize prices, availability labels, and promotional text into consistent values.
- Attach source URL, page type, and crawl timestamp to every record.

Deliverables:

- Structured extraction pipeline
- Normalized output schema
- Source metadata mapping

Preserve the output shape:

```json
{
  "title": "Widget Pro",
  "price": 49.99,
  "availability": "in_stock",
  "promoText": "20% off today",
  "sourceUrl": "https://example-competitor.com/p/widget-pro"
}
```

### 4. Add Resilience Controls

Goal: Make the BrightCart Analytics agent robust against common scraping failures.

Checklist:

- Implement retry and timeout handling for transient page-load or parsing failures.
- Detect and skip duplicate records across repeated BrightCart Analytics runs.
- Surface explicit failure states for pages that remain unprocessable after retries.

Deliverables:

- Retry and timeout controls
- Duplicate detection logic
- Failure state handling

### 5. Wire Storage Output

Goal: Persist BrightCart Analytics scrape results for reliable downstream consumption.

Checklist:

- Store each run's results in a durable, append-safe format.
- Separate records by run identifier and source domain.
- Preserve normalized fields and crawl metadata in storage.

Deliverables:

- Persistent storage integration
- Run-level output partitioning
- Stored record format

### 6. Validate Autonomous Runs

Goal: Verify the agent can run end-to-end for BrightCart Analytics with minimal oversight.

Checklist:

- Run an end-to-end scrape cycle across the approved BrightCart Analytics targets.
- Confirm the output matches the defined schema and includes required metadata.
- Verify repeated runs produce consistent, non-duplicated results.

Deliverables:

- End-to-end validation results
- Schema conformance check
- Repeat-run consistency check

## Submission contract

- publish_required: true
- submission_type: github_url
- final_delivery_contract: Git repository containing the autonomous web scraper agent implementation
- required TaskLearn field/fileName: `repo_url`
- required artifact: A single Git repository URL containing the full scraper agent codebase, configuration, and validation assets.

## What to do now

Build a complete Python repository for the BrightCart Analytics autonomous web scraper agent. Include configuration, deterministic discovery, extraction and normalization, retry/timeout/duplicate handling, append-safe storage, validation assets, tests, README, `.env.example`, secret checks, and TaskLearn-ready final reports. Publish only after local validation passes and `.env`/secret-bearing files are ignored and untracked.
