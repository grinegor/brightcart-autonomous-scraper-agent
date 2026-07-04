# Final Submission

Status: pending GitHub publication and TaskLearn evaluation.

TaskLearn requires:

- `repo_url`

Public GitHub URL:

- Pending.

Validated locally:

- `python3 -m compileall brightcart_scraper scripts tests`
- `python3 -m unittest discover -s tests`
- `python3 -m brightcart_scraper.cli show-scope --config config/target_scope.json`
- `python3 -m brightcart_scraper.cli run --config config/target_scope.json --run-id validation_run`
- `python3 scripts/validate_run.py --config config/target_scope.json --run-id validation_run_repeat`
- `python3 scripts/secret_scan.py`
