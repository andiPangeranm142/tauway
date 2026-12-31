"""Docs truth gate: README numbers must match the code, or the build fails.

Adopted pattern: a rival's status-check that fails when a published figure
drifts from what the code does. Tauway claims a test count and a scenario
count in the README; this check recounts both from source and reports drift
instead of letting stale numbers ship.
"""
import re
from pathlib import Path

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
         "twelve": 12}


def count_tests(tests_dir) -> int:
    total = 0
    for path in sorted(Path(tests_dir).glob("test_*.py")):
        total += len(re.findall(r"^ {0,4}def test_", path.read_text(
            encoding="utf-8"), flags=re.M))
    return total


def check(readme_path, tests_dir, scenario_count: int) -> dict:
    readme = Path(readme_path)
    if not readme.is_file():
        raise FileNotFoundError(
            f"README not found at {readme_path!r}; run status-check from "
            "the Tauway repository root or pass --readme PATH")
    if not Path(tests_dir).is_dir():
        raise FileNotFoundError(
            f"tests directory not found at {tests_dir!r}; run status-check "
            "from the Tauway repository root or pass --tests PATH")
    text = readme.read_text(encoding="utf-8")
    failures = []
    match = re.search(r"(\d+)\s+automated\s*\n?\s*tests", text)
    actual_tests = count_tests(tests_dir)
    if match:
        claimed = int(match.group(1))
        if claimed != actual_tests:
            failures.append(
                f"README claims {claimed} automated tests, "
                f"source has {actual_tests} test functions")
    else:
        failures.append("README has no automated test count claim to check")
    match = re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|"
                      r"ten|eleven|twelve|\d+)\s+(?:attack\s+)?scenarios\b",
                      text, flags=re.I)
    if match:
        raw = match.group(1).lower()
        claimed = WORDS.get(raw, int(raw) if raw.isdigit() else None)
        if claimed != scenario_count:
            failures.append(
                f"README claims {claimed} scenarios, "
                f"red-team suite has {scenario_count}")
    return {"ok": not failures, "failures": failures,
            "tests": actual_tests, "scenarios": scenario_count}
