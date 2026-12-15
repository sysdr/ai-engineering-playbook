"""Learning to rank on a page: features per (query, doc), a pairwise logistic model."""

from __future__ import annotations
import numpy as np
from spoke_embed.text import tokens
from spoke_rag.retrieve import doc_ranking

FEATURES = [
    "rrf_rank",
    "vector",
    "bm25",
    "title_overlap",
    "is_product",
    "type_match",
]


def features(r, question: str, groups=("public",), pool: int = 30):
    """Candidate docs for a question, with one feature row each."""
    chunks, tr = r.retrieve(question, list(groups), k=pool * 3)
    docs = doc_ranking(chunks)[:pool]
    q = r.embedder.embed([question])[0]
    bm = dict(r.keyword.search(question, 500))
    qt = set(tokens(question))
    rows = []
    for rank, d in enumerate(docs, start=1):
        idx = [i for i, c in enumerate(r.chunks) if c.doc_id == d]
        title = r.chunks[idx[0]].meta["title"]
        lookup = bool(any(ch.isdigit() for ch in question) or "-" in question)
        rows.append(
            [
                1 / rank,
                float(max(r.vectors[i] @ q for i in idx)),
                max(bm.get(str(i), 0) for i in idx) / 10,
                len(qt & set(tokens(title))) / (len(qt) or 1),
                float(d.startswith(("part-", "bike-"))),
                float(d.startswith(("part-", "bike-")) == lookup),
            ]
        )
    return docs, np.array(rows)


# --8<-- [start:pairwise]
def train_pairwise(
    X_by_q: list[np.ndarray],
    y_by_q: list[np.ndarray],
    epochs: int = 300,
    lr: float = 0.1,
):
    """For each pair where doc a beats doc b, push score(a) above score(b)."""
    w = np.zeros(X_by_q[0].shape[1])
    for _ in range(epochs):
        grad = np.zeros_like(w)
        for X, y in zip(X_by_q, y_by_q):
            a, b = np.where(y[:, None] > y[None, :])  # (1) all ordered pairs
            if len(a) == 0:
                continue
            diff = X[a] - X[b]
            p = 1 / (
                1 + np.exp(-(diff @ w))
            )  # (2) P(model orders the pair right)
            grad += ((1 - p)[:, None] * diff).mean(axis=0)
        w += (
            lr * grad / len(X_by_q) - 0.001 * w
        )  # (3) small L2 keeps weights sane
    return w


# --8<-- [end:pairwise]
