"""Find exact and near-duplicate documents before they reach the index."""

from __future__ import annotations
import hashlib
from collections import defaultdict
from .ids import norm


def shingles(text: str, n: int = 5) -> set[str]:
    w = norm(text).split()
    return {" ".join(w[i : i + n]) for i in range(max(1, len(w) - n + 1))}


# --8<-- [start:minhash]
def minhash(text: str, n_hashes: int = 64) -> list[int]:
    """A 64-number fingerprint. Two texts share about J of the numbers,
    where J is the share of 5-word phrases they have in common."""
    sh = shingles(text)
    return [
        min(
            int.from_bytes(
                hashlib.blake2b(f"{i}:{s}".encode(), digest_size=8).digest(),
                "big",
            )
            for s in sh
        )
        for i in range(n_hashes)
    ]


def near_duplicates(
    docs: dict[str, str], bands: int = 16, threshold: float = 0.8
) -> list[tuple[str, str, float]]:
    sigs = {d: minhash(t) for d, t in docs.items()}
    rows = len(next(iter(sigs.values()))) // bands
    buckets = defaultdict(set)
    for d, sig in sigs.items():  # (1) docs that agree on a whole band
        for b in range(bands):  #     land in the same bucket
            buckets[(b, tuple(sig[b * rows : (b + 1) * rows]))].add(d)
    pairs = {
        tuple(sorted((a, c)))
        for group in buckets.values()
        if len(group) > 1
        for a in group
        for c in group
        if a != c
    }
    out = []
    for a, c in sorted(pairs):  # (2) only candidates get the full check
        j = sum(x == y for x, y in zip(sigs[a], sigs[c])) / len(sigs[a])
        if j >= threshold:
            out.append((a, c, j))
    return out


# --8<-- [end:minhash]
