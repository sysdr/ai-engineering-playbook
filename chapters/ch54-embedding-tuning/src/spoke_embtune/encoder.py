"""SpokeGPT as an embedder: run the text, average the final hidden states,
and scale the result to length 1 so a dot product is a cosine."""

from __future__ import annotations
import numpy as np
from spoke_gpt.model import Config, hidden
from spoke_gpt.tensor import Tensor, cross_entropy, l2_normalize, no_grad


def pad(tok, texts: list[str], ctx: int):
    X = np.zeros((len(texts), ctx), np.int64)
    M = np.zeros((len(texts), ctx), np.float32)
    for i, t in enumerate(texts):
        ids = tok.encode(t)[:ctx]
        X[i, :len(ids)], M[i, :len(ids)] = ids, 1
    return X, M


def encode(p, cfg: Config, X: np.ndarray, M: np.ndarray) -> Tensor:
    h = hidden(p, X, cfg)
    w = Tensor(M[..., None] / M.sum(1, keepdims=True)[..., None])  # mean over real tokens only
    return l2_normalize((h * w).sum(axis=1))


def embed(p, cfg, tok, texts: list[str], bs: int = 64) -> np.ndarray:
    with no_grad():
        return np.concatenate([encode(p, cfg, *pad(tok, texts[i:i + bs], cfg.ctx)).data
                               for i in range(0, len(texts), bs)])


# --8<-- [start:infonce]
def info_nce(q: Tensor, d: Tensor, temperature: float = 0.05) -> Tensor:
    """q[i] should match d[i] and no other row of d.

    d can hold more rows than q: the extra rows are hard negatives."""
    logits = (q @ d.transpose(1, 0)) * (1.0 / temperature)  # (1) every query vs every doc
    target = np.arange(q.shape[0])  # (2) the right doc for query i sits at column i
    return cross_entropy(logits.reshape(1, *logits.shape), target[None])  # (3) a B-way quiz
# --8<-- [end:infonce]
