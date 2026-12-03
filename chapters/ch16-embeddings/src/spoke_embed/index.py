"""Exact and approximate nearest-neighbor search, in plain NumPy."""

from __future__ import annotations
import numpy as np


# --8<-- [start:flat]
class FlatIndex:
    """Exact search: compare the query with every vector. Perfect recall."""

    def __init__(self, vectors: np.ndarray, ids: list[str], fingerprint: str):
        self.vectors, self.ids = vectors, ids
        self.fingerprint = fingerprint  # (1) which model made these

    def search(
        self, q: np.ndarray, k: int = 10, fingerprint: str = ""
    ) -> list[tuple[str, float]]:
        if fingerprint and fingerprint != self.fingerprint:  # (2)
            raise ValueError(
                f"query from {fingerprint}, index built with {self.fingerprint}"
            )
        scores = self.vectors @ q  # (3) cosine, rows are unit length
        top = np.argsort(-scores)[:k]
        return [(self.ids[i], float(scores[i])) for i in top]


# --8<-- [end:flat]


# --8<-- [start:ivf]
class IVFIndex:
    """Approximate search: group vectors into clusters, then search only the
    `nprobe` clusters whose centers are closest to the query."""

    def __init__(
        self,
        vectors: np.ndarray,
        ids: list[str],
        n_lists: int = 32,
        seed: int = 0,
    ):
        self.vectors, self.ids = vectors, ids
        rng = np.random.default_rng(seed)
        self.centers = vectors[rng.choice(len(vectors), n_lists, replace=False)]
        for _ in range(10):  # (1) k-means
            assign = np.argmax(vectors @ self.centers.T, axis=1)
            for c in range(n_lists):
                members = vectors[assign == c]
                if len(members):
                    m = members.mean(axis=0)
                    self.centers[c] = m / (np.linalg.norm(m) or 1)
        self.lists = [np.where(assign == c)[0] for c in range(n_lists)]

    def search(
        self, q: np.ndarray, k: int = 10, nprobe: int = 4
    ) -> list[tuple[str, float]]:
        near = np.argsort(-(self.centers @ q))[:nprobe]  # (2) closest clusters
        cand = np.concatenate([self.lists[c] for c in near])
        scores = self.vectors[cand] @ q  # (3) exact inside them
        top = cand[np.argsort(-scores)[:k]]
        return [(self.ids[i], float(self.vectors[i] @ q)) for i in top]


# --8<-- [end:ivf]


def ann_recall(
    exact: FlatIndex,
    approx: IVFIndex,
    queries: np.ndarray,
    k: int = 10,
    nprobe: int = 4,
) -> float:
    """Share of the true top-k that the approximate index also returns."""
    hit = 0
    for q in queries:
        truth = {i for i, _ in exact.search(q, k)}
        got = {i for i, _ in approx.search(q, k, nprobe)}
        hit += len(truth & got)
    return hit / (k * len(queries))
