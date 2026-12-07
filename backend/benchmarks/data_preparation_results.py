"""Run the /forecast data_preparation tests and save their results, with each
test's description, input, expected result and the actual API output, to
research/results/data_preparation/ (Markdown for reading, JSON for analysis).

The fast suite (`pytest -m "not slow"`) is run as well, and its totals are
saved alongside, so a results file also says whether everything else passed.

Run from backend/ with the virtualenv:

    ./venv/bin/python benchmarks/data_preparation_results.py

Commit your changes first: the git commit is recorded, and results from a
tree with uncommitted changes are marked as such.
"""
from __future__ import annotations

import ast
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent
TEST_FILE = BACKEND / "tests" / "test_forecast_data_preparation.py"
OUT_DIR = REPO / "research" / "results" / "data_preparation"


def _run_pytest(args: list[str]) -> ET.Element:
    """Run pytest with a JUnit XML report and return its <testsuite> element."""
    env = dict(os.environ)
    # Only the insights tests import the Gemini client, and none of them call
    # it; without a key that module refuses to import.
    env.setdefault("GEMINI_API_KEY", "not-used-by-tests")
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = Path(tmp) / "junit.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-o", "junit_family=xunit1",
             f"--junitxml={xml_path}", *args],
            cwd=BACKEND, env=env, check=False,
        )
        root = ET.parse(xml_path).getroot()
    return root if root.tag == "testsuite" else root.find("testsuite")


def _docstrings(path: Path) -> dict[str, dict]:
    """Split each test's docstring into description / input / expected."""
    out = {}
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            doc = ast.get_docstring(node) or ""
            parts = re.split(r"^(Input|Expected):\s*", doc, flags=re.M)
            fields = {"description": parts[0].strip()}
            for key, text in zip(parts[1::2], parts[2::2]):
                fields[key.lower()] = " ".join(text.split())
            out[node.name] = fields
    return out


def _outcome(case: ET.Element) -> str:
    for tag in ("failure", "error"):
        if case.find(tag) is not None:
            return "failed" if tag == "failure" else "error"
    return "skipped" if case.find("skipped") is not None else "passed"


def _totals(suite: ET.Element) -> dict:
    total = int(suite.get("tests", 0))
    failed, errors, skipped = (int(suite.get(k, 0)) for k in ("failures", "errors", "skipped"))
    return {
        "total": total, "passed": total - failed - errors - skipped,
        "failed": failed, "errors": errors, "skipped": skipped,
        "time_sec": round(float(suite.get("time", 0)), 2),
    }


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def _environment() -> dict:
    versions = {}
    for pkg in ("pandas", "numpy", "fastapi", "statsmodels", "scikit-learn", "pytest"):
        try:
            versions[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            pass
    return {
        "run_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": _git("rev-parse", "--short", "HEAD"),
        "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "uncommitted_changes": bool(_git("status", "--porcelain", "--", "backend", "frontend")),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": versions,
    }


def _record(case: ET.Element, docs: dict) -> dict:
    name = case.get("name")
    props = {p.get("name"): p.get("value") for p in case.iter("property")}
    # Tests record "<call label> request" and "<call label> data_preparation".
    calls: dict[str, dict] = {}
    for key, value in props.items():
        label, _, kind = key.rpartition(" ")
        if kind in ("request", "data_preparation"):
            calls.setdefault(label, {})[kind] = json.loads(value)
    failure = case.find("failure") if case.find("failure") is not None else case.find("error")
    return {
        "test": name,
        "outcome": _outcome(case),
        "time_sec": round(float(case.get("time", 0)), 3),
        **docs.get(name, {}),
        "actual": [{"call": label, **call} for label, call in calls.items()],
        "failure_message": failure.get("message") if failure is not None else None,
    }


def _markdown(data: dict) -> str:
    env, focus, suite = data["environment"], data["data_preparation_tests"], data["fast_suite"]
    lines = [
        "# Data preparation warnings in `POST /forecast`: test results",
        "",
        "Generated by `backend/benchmarks/data_preparation_results.py`. Do not edit by hand; re-run the script.",
        "",
        f"- Run at (UTC): {env['run_at_utc']}",
        f"- Code: commit `{env['git_commit']}` on `{env['git_branch']}`"
        + (" (with uncommitted changes)" if env["uncommitted_changes"] else ""),
        f"- Python {env['python']} on {env['platform']}",
        "- Packages: " + ", ".join(f"{k} {v}" for k, v in env["packages"].items()),
        "",
        "## What is tested",
        "",
        "`preprocess()` records every fault it handles in a report. These tests check that `POST /forecast` "
        "returns that report's warnings to the client as a JSON-safe `data_preparation` block, for single-target, "
        "multi-target and group forecasts. Model training is replaced by near-instant stand-in models, so only "
        "the API and data preparation are exercised.",
        "",
        "## Summary",
        "",
        "| Run | Tests | Passed | Failed | Errors | Skipped | Time (s) |",
        "|---|---|---|---|---|---|---|",
        f"| Data preparation tests | {focus['totals']['total']} | {focus['totals']['passed']} | {focus['totals']['failed']} "
        f"| {focus['totals']['errors']} | {focus['totals']['skipped']} | {focus['totals']['time_sec']} |",
        f"| Fast suite (`-m \"not slow\"`) | {suite['total']} | {suite['passed']} | {suite['failed']} "
        f"| {suite['errors']} | {suite['skipped']} | {suite['time_sec']} |",
        "",
        "| Test | Result | Time (s) |",
        "|---|---|---|",
        *[f"| `{t['test']}` | {t['outcome']} | {t['time_sec']} |" for t in focus["tests"]],
        "",
        "## Tests",
    ]
    for t in focus["tests"]:
        lines += [
            "", f"### `{t['test']}`", "",
            f"**Result:** {t['outcome']} ({t['time_sec']} s)", "",
            f"**Description:** {t.get('description', '')}", "",
            f"**Input:** {t.get('input', '')}", "",
            f"**Expected:** {t.get('expected', '')}", "",
            "**Actual:**",
        ]
        for call in t["actual"]:
            lines += ["", f"*{call['call']}*: request `{json.dumps(call.get('request'))}`", ""]
            prep = call.get("data_preparation") or {}
            preps = prep.items() if "warnings" not in prep else [(None, prep)]
            for target, p in preps:
                prefix = f"`{target}`: " if target else ""
                if not p:
                    lines.append(f"- {prefix}no data_preparation returned")
                    continue
                dr = p.get("date_range") or {}
                lines.append(
                    f"- {prefix}date range {dr.get('start')} to {dr.get('end')} ({dr.get('span_days')} days), "
                    f"frequency `{p.get('inferred_frequency')}`, metric kind `{p.get('metric_kind')}`, "
                    f"rows {p.get('original_rows')} uploaded, {p.get('final_rows')} after preparation"
                )
                for w in p.get("warnings") or ["(no warnings)"]:
                    lines.append(f"  - Warning: {w}")
                lines.append(f"  - Keys returned: {', '.join(f'`{k}`' for k in p)}")
        if t.get("failure_message"):
            lines += ["", f"**Failure:** {t['failure_message']}"]
    return "\n".join(lines) + "\n"


def main() -> int:
    focus_suite = _run_pytest([str(TEST_FILE.relative_to(BACKEND))])
    full_suite = _run_pytest(["-m", "not slow"])
    docs = _docstrings(TEST_FILE)
    data = {
        "environment": _environment(),
        "data_preparation_tests": {
            "file": str(TEST_FILE.relative_to(REPO)),
            "totals": _totals(focus_suite),
            "tests": [_record(c, docs) for c in focus_suite.iter("testcase")],
        },
        "fast_suite": _totals(full_suite),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "test_results.json").write_text(json.dumps(data, indent=2) + "\n")
    (OUT_DIR / "test_results.md").write_text(_markdown(data))
    print(f"Wrote {OUT_DIR.relative_to(REPO)}/test_results.md and test_results.json")
    ok = data["data_preparation_tests"]["totals"]["passed"] == data["data_preparation_tests"]["totals"]["total"]
    return 0 if ok and full_suite.get("failures") == "0" and full_suite.get("errors") == "0" else 1


if __name__ == "__main__":
    sys.exit(main())
