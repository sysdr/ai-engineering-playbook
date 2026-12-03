"""BM25 keyword search. It finds exact strings like SC-DR-12 that embeddings blur."""

from __future__ import annotations
import math
from collections import Counter
from .text import tokens


# --8<-- [start:bm25]
class BM25:
    def __init__(
        self, texts: list[str], ids: list[str], k1: float = 1.2, b: float = 0.75
    ):
        self.ids, self.k1, self.b = ids, k1, b
        self.docs = [Counter(tokens(t)) for t in texts]
        self.len = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.len) / len(self.len)
        df = Counter(w for d in self.docs for w in d)
        n = len(texts)
        self.idf = {
            w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()
        }

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        scores = []
        for d, L, doc_id in zip(self.docs, self.len, self.ids):
            s = 0.0
            for w in tokens(query):
                tf = d.get(w, 0)
                if tf:  # rare words count more (idf), repeats saturate (k1)
                    s += (
                        self.idf[w]
                        * tf
                        * (self.k1 + 1)
                        / (tf + self.k1 * (1 - self.b + self.b * L / self.avg))
                    )
            scores.append((doc_id, s))
        scores.sort(key=lambda x: -x[1])
        return [x for x in scores[:k] if x[1] > 0]


# --8<-- [end:bm25]
