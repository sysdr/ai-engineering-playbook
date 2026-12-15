"""A query adapter: learn one matrix that bends query vectors toward the
right docs. The doc index is untouched, so nothing gets re-embedded, and it
works on top of any embedder, including an API you cannot fine-tune."""

from __future__ import annotations
import numpy as np
from spoke_gpt.tensor import Tensor, l2_normalize
from spoke_gpt.train import AdamW
from .encoder import info_nce


# --8<-- [start:adapter]
def train_adapter(qv: np.ndarray, doc_of: np.ndarray, dv: np.ndarray, hard: bool = False,
                  steps: int = 300, bs: int = 32, lr: float = 1e-2,
                  seed: int = 54) -> np.ndarray:
    """qv: query vectors, doc_of: index of each query's doc, dv: doc vectors."""
    rng, dim = np.random.default_rng(seed), qv.shape[1]
    W = Tensor(np.eye(dim), requires_grad=True)  # (1) starts as "change nothing"
    opt = AdamW([W], lr=lr, wd=0.0)
    wrong = np.where(np.arange(len(dv))[None] == doc_of[:, None], -9, qv @ dv.T).argmax(1)
    for _ in range(steps):
        docs = rng.choice(np.unique(doc_of), bs, replace=False)
        i = np.array([rng.choice(np.flatnonzero(doc_of == d)) for d in docs])
        cols = np.concatenate([doc_of[i], wrong[i]]) if hard else doc_of[i]  # (2) hard negatives
        q = l2_normalize(Tensor(qv[i]) @ W)  # (3) only the query side moves
        info_nce(q, Tensor(dv[cols])).backward()
        opt.step(lr)
    return W.data
# --8<-- [end:adapter]


def apply(W: np.ndarray, qv: np.ndarray) -> np.ndarray:
    v = qv @ W
    return v / np.linalg.norm(v, axis=1, keepdims=True)
