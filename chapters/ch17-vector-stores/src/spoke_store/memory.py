"""An in-memory vector store with payload filters, to see what real stores do inside."""

from __future__ import annotations
from typing import Callable
import numpy as np
from spoke_embed.index import IVFIndex

Filter = Callable[[dict], bool]


class MemoryStore:
    def __init__(self, dim: int, n_lists: int = 16):
        self.dim, self.n_lists = dim, n_lists
        self.ids: list[str] = []
        self.vecs = np.zeros((0, dim), dtype=np.float32)
        self.payloads: list[dict] = []
        self.deleted: set[int] = set()  # tombstones, like most real stores
        self._ivf = None

    def upsert(
        self, ids: list[str], vecs: np.ndarray, payloads: list[dict]
    ) -> None:
        pos = {i: n for n, i in enumerate(self.ids)}
        for i, v, p in zip(ids, vecs, payloads):
            if i in pos:  # an update is delete + insert
                self.deleted.add(pos[i])
            self.ids.append(i)
            self.vecs = np.vstack([self.vecs, v[None, :].astype(np.float32)])
            self.payloads.append(p)
            pos[i] = len(self.ids) - 1
        self._ivf = None

    def delete(self, ids: set[str]) -> None:
        self.deleted |= {n for n, i in enumerate(self.ids) if i in ids}

    def compact(self) -> None:
        """Rewrite without tombstones. Real stores run this in the background."""
        keep = [n for n in range(len(self.ids)) if n not in self.deleted]
        self.ids = [self.ids[n] for n in keep]
        self.vecs = self.vecs[keep]
        self.payloads = [self.payloads[n] for n in keep]
        self.deleted, self._ivf = set(), None

    def _index(self) -> IVFIndex:
        if self._ivf is None:
            self._ivf = IVFIndex(
                self.vecs,
                list(range(len(self.ids))),
                n_lists=min(self.n_lists, len(self.ids)),
            )
        return self._ivf

    # --8<-- [start:filters]
    def search(
        self,
        q: np.ndarray,
        k: int,
        where: Filter | None = None,
        mode: str = "in",
        nprobe: int = 2,
    ) -> list[str]:
        ok = lambda n: (
            n not in self.deleted and (where is None or where(self.payloads[n]))
        )
        ivf = self._index()
        order = np.argsort(-(ivf.centers @ q))  # clusters, nearest first
        if mode == "post":  # (1) search, then filter
            cand = np.concatenate([ivf.lists[c] for c in order[:nprobe]])
            top = cand[np.argsort(-(self.vecs[cand] @ q))][:k]
            return [self.ids[n] for n in top if ok(n)]
        if mode == "pre":  # (2) filter, then scan all
            cand = np.array([n for n in range(len(self.ids)) if ok(n)], dtype=int)
            if len(cand) == 0:
                return []
            top = cand[np.argsort(-(self.vecs[cand] @ q))][:k]
            return [self.ids[n] for n in top]
        found: list[int] = []  # (3) filter inside the index:
        for probed, c in enumerate(order, start=1):  # keep probing clusters
            found += [
                n for n in ivf.lists[c] if ok(n)
            ]  # until k matches are in hand
            if len(found) >= k and probed >= nprobe:
                break
        found = sorted(found, key=lambda n: -(self.vecs[n] @ q))
        return [self.ids[n] for n in found[:k]]

    # --8<-- [end:filters]
