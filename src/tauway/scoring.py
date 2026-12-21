"""Incentive scoring: a naive baseline and the hardened policy Tauway ships.

The hardened policy closes the four holes that quality-only scoring leaves:
freshness (answers bind to this round's challenge), deduplication (one unit
of work is paid once, to the earliest submitter), a quality floor clear of
evaluator noise, and median-of-k sampling instead of one lucky draw.
"""
import hashlib
import statistics
from dataclasses import dataclass


@dataclass
class Response:
    uid: int
    payload: str
    challenge: str
    quality_samples: list
    arrived: float


def payload_hash(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def naive_score(responses: list) -> dict:
    """What a competent first pass writes: pay mean quality, ask nothing else."""
    return {r.uid: max(0.0, statistics.mean(r.quality_samples) if r.quality_samples else 0.0)
            for r in responses}


def hardened_score(responses: list, *, challenge: str,
                   quality_floor: float = 0.30) -> dict:
    scores = {r.uid: 0.0 for r in responses}
    seen: dict[str, int] = {}
    for r in sorted(responses, key=lambda x: x.arrived):
        if r.challenge != challenge:
            continue  # stale replay: answer was not produced for this round
        digest = payload_hash(r.payload)
        if digest in seen:
            continue  # copy or Sybil fan-out: work already paid to its author
        seen[digest] = r.uid
        quality = statistics.median(r.quality_samples) if r.quality_samples else 0.0
        if quality < quality_floor:
            continue  # lazy or noise: below the floor earns nothing
        scores[r.uid] = quality
    return scores


def to_weights(scores: dict) -> dict:
    total = sum(max(0.0, v) for v in scores.values())
    if total <= 0:
        return {k: 0.0 for k in scores}
    return {k: max(0.0, v) / total for k, v in scores.items()}
