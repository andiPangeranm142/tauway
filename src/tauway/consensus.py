"""Validator-side aggregation: naive mean against a defended policy.

Miner-side scoring decides what an answer is worth. Aggregation decides
what a validator's weight vector does to everyone else. The naive policy is
a stake-weighted mean, which lets colluding or majority stake drag rewards
to an attacker miner. The defended policy clips each miner's weight at the
stake-weighted median across validators, caps any single validator's
effective stake, and pays no dividend to lazy or copying validators.

This is a measurement model for mechanism design, not a claim to reproduce
the chain epoch. Fidelity to the real epoch is what mainnet replay tools
prove; Tauway measures how much a defense changes attacker share.
"""
import statistics


def _normalize(weights: dict) -> dict:
    total = sum(max(0.0, v) for v in weights.values())
    if total <= 0:
        return {k: 0.0 for k in weights}
    return {k: max(0.0, v) / total for k, v in weights.items()}


def naive_aggregate(validators: list) -> dict:
    """Stake-weighted mean of validator weight vectors."""
    totals: dict = {}
    for validator in validators:
        for uid, weight in validator["weights"].items():
            totals[uid] = totals.get(uid, 0.0) + validator["stake"] * weight
    return _normalize(totals)


def _stake_weighted_median(pairs: list) -> float:
    pairs = sorted(pairs)
    total = sum(stake for _, stake in pairs)
    if total <= 0:
        return 0.0
    running = 0.0
    for value, stake in pairs:
        running += stake
        if running >= total / 2:
            return value
    return pairs[-1][0]


def defended_aggregate(validators: list, stake_cap_share: float = 0.25) -> dict:
    """Median clipping plus a per-validator effective stake cap."""
    total_stake = sum(v["stake"] for v in validators)
    cap = stake_cap_share * total_stake
    effective = [(min(v["stake"], cap), v["weights"]) for v in validators]
    uids = {uid for _, weights in effective for uid in weights}
    totals = {}
    for uid in uids:
        pairs = [(weights.get(uid, 0.0), stake)
                 for stake, weights in effective]
        totals[uid] = _stake_weighted_median(pairs)
    return _normalize(totals)


def naive_dividends(validators: list) -> dict:
    return _normalize({v["uid"]: v["stake"] for v in validators})


def defended_dividends(validators: list) -> dict:
    """No dividend for lazy (uniform) or copying (duplicate) validators."""
    seen_vectors = set()
    paid = {}
    for validator in validators:
        vector = tuple(sorted(validator["weights"].items()))
        values = list(validator["weights"].values())
        lazy = len(values) > 1 and statistics.pstdev(values) == 0
        copying = vector in seen_vectors
        seen_vectors.add(vector)
        paid[validator["uid"]] = 0.0 if (lazy or copying) else validator["stake"]
    return _normalize(paid)
