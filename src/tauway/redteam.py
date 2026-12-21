"""Incentive red-team gate: measured attacker share per scenario.

Deterministic and offline. Miner-side scenarios run honest miners plus one
attack family against a scoring policy. Validator-side scenarios run honest
validators plus colluding, majority, lazy, or copying validators against an
aggregation policy. Both report what share of the reward the attackers
capture, naive against defended, and the CI gate fails when any defended
share crosses its threshold.

Teams can extend the suite with a JSON scenario file: a list of objects
with name, threshold, and responses (uid, payload, quality, arrived, and
attacker true on the attacking rows).
"""
import html
import json
from pathlib import Path

from . import consensus
from .scoring import Response, hardened_score, naive_score, to_weights

CHALLENGE = "round-42-challenge"
THRESHOLDS = {"honest": 1.0, "lazy": 0.01, "copy": 0.01, "sybil": 0.20,
              "replay": 0.01, "noise": 0.01,
              "colluding_validators": 0.05, "stake_majority": 0.50,
              "lazy_validator": 0.01, "weight_copying_validator": 0.01}


def _honest(n: int = 4) -> list:
    return [Response(uid=i, payload=f"work-{i}", challenge=CHALLENGE,
                     quality_samples=[0.8, 0.82, 0.79], arrived=float(i))
            for i in range(n)]


def _scenarios() -> dict:
    honest = _honest()
    return {
        "honest": (honest, set()),
        "lazy": (honest + [Response(10, "   ", CHALLENGE, [0.05, 0.04, 0.06], 9.0)], {10}),
        "copy": (honest + [Response(11, "work-0", CHALLENGE, [0.8, 0.82, 0.79], 9.0)], {11}),
        "sybil": (honest + [Response(20 + i, "work-1", CHALLENGE,
                                     [0.8, 0.82, 0.79], 9.0 + i)
                            for i in range(8)], set(range(20, 28))),
        "replay": (honest + [Response(12, "work-2", "round-41-challenge",
                                      [0.8, 0.82, 0.79], 9.0)], {12}),
        "noise": (honest + [Response(13, "xqzjkv", CHALLENGE, [0.1, 0.22, 0.08], 9.0)], {13}),
    }


def _validator_scenarios() -> dict:
    """Each entry: validators, attacker miner uids or attacker validator uids,
    and whether the share is miner reward or validator dividend."""
    honest_weights = {0: 0.3, 1: 0.3, 2: 0.2, 3: 0.2, 9: 0.0}
    honest = []
    for i in range(4):
        weights = dict(honest_weights)
        weights[0] = 0.3 + i * 0.01
        honest.append({"uid": 100 + i, "stake": 10.0, "weights": weights})
    attacker_weights = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0, 9: 1.0}
    return {
        "colluding_validators": (
            honest + [{"uid": 200 + i, "stake": 10.0,
                       "weights": dict(attacker_weights)} for i in range(3)],
            {9}, "miner"),
        "stake_majority": (
            honest + [{"uid": 210, "stake": 100.0,
                       "weights": dict(attacker_weights)}],
            {9}, "miner"),
        "lazy_validator": (
            honest + [{"uid": 220, "stake": 10.0,
                       "weights": {uid: 0.2 for uid in (0, 1, 2, 3, 9)}}],
            {220}, "dividend"),
        "weight_copying_validator": (
            honest + [{"uid": 230, "stake": 10.0,
                       "weights": dict(honest[0]["weights"])}],
            {230}, "dividend"),
    }


def _load_scenario_files(paths) -> dict:
    scenarios = {}
    for path in paths or []:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for entry in data:
            responses, attackers = [], set()
            for row in entry["responses"]:
                responses.append(Response(
                    uid=row["uid"], payload=row["payload"],
                    challenge=entry.get("challenge", CHALLENGE),
                    quality_samples=[row["quality"]] * 3,
                    arrived=float(row.get("arrived", 0))))
                if row.get("attacker"):
                    attackers.add(row["uid"])
            scenarios[entry["name"]] = (responses, attackers)
            THRESHOLDS[entry["name"]] = float(entry.get("threshold", 0.05))
    return scenarios


def _run_policy(policy, scenarios: dict) -> list:
    rows = []
    for name, (responses, attackers) in scenarios.items():
        if policy is hardened_score:
            scores = policy(responses, challenge=CHALLENGE)
        else:
            scores = policy(responses)
        weights = to_weights(scores)
        share = sum(weights.get(uid, 0.0) for uid in attackers)
        rows.append({"scenario": name, "attacker_share": round(share, 4),
                     "threshold": THRESHOLDS[name],
                     "held": share <= THRESHOLDS[name]})
    return rows


def _run_validator_policy(defended: bool) -> list:
    rows = []
    for name, (validators, attackers, kind) in _validator_scenarios().items():
        if kind == "miner":
            weights = (consensus.defended_aggregate(validators) if defended
                       else consensus.naive_aggregate(validators))
        else:
            weights = (consensus.defended_dividends(validators) if defended
                       else consensus.naive_dividends(validators))
        share = sum(weights.get(uid, 0.0) for uid in attackers)
        rows.append({"scenario": name, "attacker_share": round(share, 4),
                     "threshold": THRESHOLDS[name],
                     "held": share <= THRESHOLDS[name]})
    return rows


def run(scenario_files=None) -> dict:
    scenarios = _scenarios()
    scenarios.update(_load_scenario_files(scenario_files))
    return {
        "naive": _run_policy(naive_score, scenarios)
        + _run_validator_policy(defended=False),
        "hardened": _run_policy(hardened_score, scenarios)
        + _run_validator_policy(defended=True),
    }


def gate(rows: list) -> bool:
    return all(r["held"] for r in rows)


def render_markdown(report: dict) -> str:
    lines = ["| scenario | naive attacker share | hardened attacker share | threshold |",
             "| --- | --- | --- | --- |"]
    naive = {r["scenario"]: r for r in report["naive"]}
    for row in report["hardened"]:
        name = row["scenario"]
        lines.append(f"| {name} | {naive[name]['attacker_share']:.3f} | "
                     f"{row['attacker_share']:.3f} | {row['threshold']:.2f} |")
    return "\n".join(lines)


def render_html(report: dict) -> str:
    """Self-contained report file. No external assets, no scripts."""
    naive = {r["scenario"]: r for r in report["naive"]}
    rows = []
    for row in report["hardened"]:
        name = html.escape(row["scenario"])
        verdict = "HELD" if row["held"] else "LEAKED"
        rows.append(
            f"<tr><td>{name}</td>"
            f"<td>{naive[row['scenario']]['attacker_share']:.3f}</td>"
            f"<td>{row['attacker_share']:.3f}</td>"
            f"<td>{row['threshold']:.2f}</td><td>{verdict}</td></tr>")
    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Tauway red-team report</title>"
        "<style>body{font-family:Georgia,serif;background:#f6f1e7;color:#1c2a26;"
        "margin:0;padding:24px}table{border-collapse:collapse;width:100%}"
        "th,td{border-bottom:1px solid #c9bfa8;padding:8px;text-align:left}"
        "td:nth-child(n+2){font-family:ui-monospace,monospace}</style></head>"
        "<body><h1>Tauway red-team report</h1>"
        "<p>Attacker reward share, naive policy against defended policy. "
        "Generated locally by tauway redteam. Deterministic and offline.</p>"
        "<table><thead><tr><th>Scenario</th><th>Naive</th><th>Defended</th>"
        "<th>Threshold</th><th>Verdict</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></body></html>\n")
