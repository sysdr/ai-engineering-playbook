"""Near-duplicate removal with MinHash and LSH, the method used on
web-scale pretraining sets, shrunk to fit a few thousand tickets."""

from __future__ import annotations
import hashlib
import re
import numpy as np

PRIME = (1 << 61) - 1


def shingles(text: str, n: int = 3) -> set[int]:
    w = re.sub(r"\d+", "0", text.lower()).split()  # order numbers should not make tickets differ
    grams = [" ".join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))]
    return {int.from_bytes(hashlib.blake2b(g.encode(), digest_size=4).digest()) for g in grams}


# --8<-- [start:minhash]
def signature(sh: set[int], perms: int = 64, seed: int = 56) -> np.ndarray:
    rng = np.random.default_rng(seed)
    # 32-bit a and x, so a * x fits in 64 bits
    a = rng.integers(1, 1 << 32, perms, dtype=np.uint64)
    b = rng.integers(0, 1 << 32, perms, dtype=np.uint64)
    x = np.array(sorted(sh), dtype=np.uint64)[:, None]
    return ((x * a + b) % PRIME).min(axis=0)  # (1) min hash per permutation


def near_duplicates(texts: list[str], bands: int = 16, rows: int = 4) -> set[int]:
    """Indices to drop: each is ~70%+ similar to an earlier text."""
    sigs = [signature(shingles(t), bands * rows) for t in texts]
    buckets: dict[tuple, int] = {}
    drop = set()
    for i, s in enumerate(sigs):
        for b in range(bands):  # (2) same band, same bucket: a candidate pair
            key = (b, s[b * rows:(b + 1) * rows].tobytes())
            j = buckets.setdefault(key, i)
            if j != i and np.mean(sigs[j] == s) >= 0.7:  # (3) confirm with the full signature
                drop.add(i)
                break
    return drop
# --8<-- [end:minhash]


def jaccard(a: str, b: str) -> float:
    x, y = shingles(a), shingles(b)
    return len(x & y) / len(x | y)
