"""Dated scan history with direction deltas.

Adopted pattern: a rival records every live read so a direction can be
compared against a longer window, including when an earlier direction is
overturned. Tauway scan figures are dated observations; appending them to a
JSONL history makes the trend re-readable instead of anecdotal.
"""
import datetime
import json
from pathlib import Path

KEYS = ("subnets_read", "thin_liquidity")


def append(path, summary: dict, when: str = None) -> dict:
    path = Path(path)
    previous = None
    if path.exists():
        lines = [ln for ln in path.read_text(encoding="utf-8").splitlines()
                 if ln.strip()]
        if lines:
            previous = json.loads(lines[-1])
    record = {
        "at": when or datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
        **{key: summary[key] for key in KEYS},
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
    delta = None
    if previous:
        delta = {key: record[key] - previous[key] for key in KEYS}
    return {"record": record, "delta": delta}


def render(result: dict) -> str:
    record = result["record"]
    line = (f"history {record['at']}: subnets {record['subnets_read']}, "
            f"thin {record['thin_liquidity']}")
    if result["delta"] is None:
        return line + " (first recorded read, no delta yet)"
    delta = result["delta"]
    return (line + f" (delta subnets {delta['subnets_read']:+d}, "
            f"thin {delta['thin_liquidity']:+d} since previous read)")
