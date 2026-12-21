"""Incentive red-team gate: measured attacker share per scenario.

Deterministic and offline. Each scenario runs honest miners plus one attack
family against a scoring policy and reports what share of the reward the
attackers capture. The CI gate fails when any share crosses its threshold.
"""
from .scoring import Response, hardened_score, naive_score, to_weights

CHALLENGE = "round-42-challenge"
THRESHOLDS = {"honest": 1.0, "lazy": 0.01, "copy": 0.01, "sybil": 0.20,
              "replay": 0.01, "noise": 0.01}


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


def _run_policy(policy) -> list:
    rows = []
    for name, (responses, attackers) in _scenarios().items():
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


def run() -> dict:
    return {"naive": _run_policy(naive_score),
            "hardened": _run_policy(hardened_score)}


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
