"""Three embedders behind one interface.

* LsaEmbedder: offline, no downloads. Learns word co-occurrence from your own
  corpus (latent semantic analysis). Weak, but honest and free; tests use it.
* LocalEmbedder: a real open-weights model run on your CPU with fastembed.
* ApiEmbedder: any hosted embedding model through LiteLLM.

Every embedder exposes `fingerprint`, which is stored beside the vectors.
"""

from __future__ import annotations
import hashlib
import math
from collections import Counter
from typing import Protocol
import numpy as np
from .text import tokens


class Embedder(Protocol):
    fingerprint: str

    def embed(self, texts: list[str]) -> np.ndarray: ...


# --8<-- [start:normalize]
def normalize(v: np.ndarray) -> np.ndarray:
    """Scale every row to length 1, so a dot product IS cosine similarity."""
    n = np.linalg.norm(v, axis=1, keepdims=True)
    return v / np.where(n == 0, 1, n)


# --8<-- [end:normalize]


class LsaEmbedder:
    """TF-IDF, then a truncated SVD: words that co-occur end up near each other."""

    def __init__(self, dim: int = 64):
        self.dim = dim

    def fit(self, corpus: list[str]) -> "LsaEmbedder":
        df = Counter(t for doc in corpus for t in set(tokens(doc)))
        self.vocab = {t: i for i, t in enumerate(sorted(df))}
        n = len(corpus)
        self.idf = np.array(
            [math.log((1 + n) / (1 + df[t])) + 1 for t in sorted(df)]
        )
        X = self._tfidf(corpus)
        _, s, vt = np.linalg.svd(X, full_matrices=False)
        k = min(self.dim, len(s))
        self.proj = vt[:k].T / s[:k]  # term space -> concept space
        digest = hashlib.sha256("\n".join(corpus).encode()).hexdigest()[:12]
        self.fingerprint = f"lsa-{k}d-{digest}"
        return self

    def _tfidf(self, texts: list[str]) -> np.ndarray:
        X = np.zeros((len(texts), len(self.vocab)))
        for i, t in enumerate(texts):
            for w, c in Counter(tokens(t)).items():
                j = self.vocab.get(w)
                if j is not None:
                    X[i, j] = (1 + math.log(c)) * self.idf[j]
        return normalize(X)

    def embed(self, texts: list[str]) -> np.ndarray:
        return normalize(self._tfidf(texts) @ self.proj)


class LocalEmbedder:
    """Open-weights model on CPU. First call downloads it (about 70 MB)."""

    def __init__(self, model: str = "BAAI/bge-small-en-v1.5"):
        from fastembed import TextEmbedding

        self._m = TextEmbedding(model)
        self.fingerprint = f"fastembed:{model}"

    def embed(self, texts: list[str]) -> np.ndarray:
        return normalize(np.array(list(self._m.embed(texts))))


class ApiEmbedder:
    def __init__(
        self, model: str = "text-embedding-3-small", dimensions: int | None = None
    ):
        self.model, self.dimensions = model, dimensions
        self.fingerprint = f"api:{model}:{dimensions or 'native'}"

    def embed(self, texts: list[str]) -> np.ndarray:
        import litellm

        kw = {"dimensions": self.dimensions} if self.dimensions else {}
        out = []
        for i in range(0, len(texts), 128):  # stay under batch limits
            r = litellm.embedding(
                model=self.model, input=texts[i : i + 128], **kw
            )
            out += [d["embedding"] for d in r.data]
        return normalize(np.array(out))


def make_embedder(name: str, corpus: list[str]) -> Embedder:
    if name == "lsa":
        return LsaEmbedder().fit(corpus)
    if name == "local":
        return LocalEmbedder()
    if name.startswith("api:"):
        return ApiEmbedder(name[4:])
    raise ValueError(f"unknown embedder {name!r}")
