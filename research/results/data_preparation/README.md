# Results: data preparation warnings in `POST /forecast`

Evidence that the warnings `preprocess()` produces while preparing a history (typo dates excluded, spikes replaced, empty periods counted as 0…) reach the API response and the app. See PR #3 and the `data_preparation` section of the README's API reference.

| File | What it holds |
|---|---|
| [`test_results.md`](test_results.md) | Automated tests: description, input, expected result and the actual API output for each test, plus fast-suite totals and the environment (commit, Python and package versions) |
| [`test_results.json`](test_results.json) | The same, machine-readable |
| [`ui_check.md`](ui_check.md) | Manual check in the running app, with screenshots in `images/` |
| [`ui_check_input.csv`](ui_check_input.csv) | The file used in the manual check |

Regenerate the test results from `backend/` (commit first, so the commit is recorded cleanly):

```bash
./venv/bin/python benchmarks/data_preparation_results.py
```
