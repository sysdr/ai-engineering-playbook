"""`spoke-store bench`: recall@10, p95 latency and memory for each store and setting.

Runs on synthetic vectors at a size you choose, so you can see where each
choice starts to matter, then on the real help center for the filter test.
"""

from __future__ import annotations
import argparse
import os
import time
import numpy as np
from spoke_embed.embedders import normalize
from spoke_embed.index import FlatIndex, IVFIndex
from .compress import binary_search_rescored, memory_mb, to_binary, to_int8
from .memory import MemoryStore


def p95(xs):
    return float(np.percentile(xs, 95)) * 1000


def clustered(n: int, dim: int, seed: int = 0) -> np.ndarray:
    """Synthetic vectors with topic clusters, closer to real embeddings than pure noise."""
    rng = np.random.default_rng(seed)
    centers = rng.normal(size=(64, dim))
    return normalize(
        centers[rng.integers(0, 64, n)] + 0.6 * rng.normal(size=(n, dim))
    ).astype(np.float32)


def near_queries(
    X: np.ndarray, n_q: int, noise: float = 0.5, seed: int = 1
) -> np.ndarray:
    """Queries that paraphrase a stored item: a known neighbor plus noise."""
    rng = np.random.default_rng(seed)
    base = X[rng.integers(0, len(X), n_q)]
    return normalize(
        base + noise * rng.normal(size=base.shape) / np.sqrt(X.shape[1])
    ).astype(np.float32)


def bench(
    n: int = 50_000, dim: int = 384, n_q: int = 100, k: int = 10
) -> list[dict]:
    X = clustered(n, dim)
    Q = near_queries(X, n_q)
    ids = [str(i) for i in range(n)]
    flat = FlatIndex(X, ids, "synthetic")
    truth, lat = [], []
    for q in Q:
        t = time.perf_counter()
        truth.append({i for i, _ in flat.search(q, k)})
        lat.append(time.perf_counter() - t)
    rows = [
        {
            "setup": "exact float32",
            "recall@10": 1.0,
            "p95_ms": p95(lat),
            "mem_mb": memory_mb(n, dim),
        }
    ]
    ivf = IVFIndex(X, ids, n_lists=int(np.sqrt(n)))
    for nprobe in (1, 4, 16):
        got, lat = [], []
        for q in Q:
            t = time.perf_counter()
            got.append({i for i, _ in ivf.search(q, k, nprobe)})
            lat.append(time.perf_counter() - t)
        rows.append(
            {
                "setup": f"IVF nprobe={nprobe}",
                "recall@10": _rec(truth, got, k),
                "p95_ms": p95(lat),
                "mem_mb": memory_mb(n, dim),
            }
        )
    q8, scale = to_int8(X)
    got, lat = [], []
    for q in Q:
        t = time.perf_counter()
        s = (q8.astype(np.float32) @ q) * scale / 127
        got.append({ids[i] for i in np.argsort(-s)[:k]})
        lat.append(time.perf_counter() - t)
    rows.append(
        {
            "setup": "exact int8",
            "recall@10": _rec(truth, got, k),
            "p95_ms": p95(lat),
            "mem_mb": memory_mb(n, dim, "int8"),
        }
    )
    codes = to_binary(X)
    for over in (1, 4, 10):
        got, lat = [], []
        for q in Q:
            t = time.perf_counter()
            got.append(
                {ids[i] for i in binary_search_rescored(q, codes, X, k, over)}
            )
            lat.append(time.perf_counter() - t)
        rows.append(
            {
                "setup": f"binary + rescore x{over}",
                "recall@10": _rec(truth, got, k),
                "p95_ms": p95(lat),
                "mem_mb": memory_mb(n, dim, "binary"),
            }
        )
    return rows


def _rec(truth, got, k):
    return sum(len(a & b) for a, b in zip(truth, got)) / (k * len(truth))


def filter_demo(
    n: int = 20_000, dim: int = 64, share: float = 0.02, k: int = 10
) -> dict:
    """A selective filter: only `share` of the vectors are visible to this user."""
    rng = np.random.default_rng(3)
    X = clustered(n, dim)
    store = MemoryStore(dim, n_lists=64)
    store.upsert(
        [str(i) for i in range(n)],
        X,
        [
            {"audience": "public" if rng.random() < share else "staff"}
            for _ in range(n)
        ],
    )
    Q = clustered(50, dim, seed=4)
    where = lambda p: p["audience"] == "public"
    out = {}
    for mode in ("post", "pre", "in"):
        counts, lat = [], []
        for q in Q:
            t = time.perf_counter()
            counts.append(len(store.search(q, k, where, mode)))
            lat.append(time.perf_counter() - t)
        out[mode] = (float(np.mean(counts)), p95(lat))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-store")
    ap.add_argument("cmd", choices=["bench", "filters"])
    ap.add_argument("-n", type=int, default=50_000)
    ap.add_argument("--dim", type=int, default=384)
    a = ap.parse_args(argv)
    if a.cmd == "bench":
        print(f"{'setup':<24}{'recall@10':>10}{'p95 ms':>9}{'memory MB':>11}")
        for r in bench(a.n, a.dim):
            print(
                f"{r['setup']:<24}{r['recall@10']:>10.3f}{r['p95_ms']:>9.2f}{r['mem_mb']:>11.1f}"
            )
    else:
        print(f"{'mode':<6}{'results (want 10)':>18}{'p95 ms':>9}")
        for m, (c, l) in filter_demo().items():
            print(f"{m:<6}{c:>18.1f}{l:>9.2f}")
