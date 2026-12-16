"""Scaled dot-product attention with a causal mask, the core operation of a transformer."""

from __future__ import annotations

import numpy as np


# --8<-- [start:attention]
def attention(x: np.ndarray, Wq: np.ndarray, Wk: np.ndarray, Wv: np.ndarray):
    """x: one row per token. Returns the new rows and the attention weights."""
    q, k, v = x @ Wq, x @ Wk, x @ Wv                 # (1) what each token looks for, offers, carries
    scores = q @ k.T / np.sqrt(k.shape[1])            # (2) every token scored against every token
    n = len(x)
    future = np.triu(np.ones((n, n), dtype=bool), 1)
    scores = np.where(future, -np.inf, scores)        # (3) causal: no peeking at later tokens
    w = np.exp(scores - scores.max(axis=1, keepdims=True))
    w = w / w.sum(axis=1, keepdims=True)              # softmax per row: weights sum to 1
    return w @ v, w                                   # (4) each output is a weighted mix of values
# --8<-- [end:attention]


def demo(tokens: list[str], d: int = 16, seed: int = 0):
    """Random projections, but one hand-set direction: 'it' should look back at 'chain'."""
    rng = np.random.default_rng(seed)
    x = rng.normal(0, 1, (len(tokens), d))
    if "chain" in tokens and "it" in tokens:
        x[tokens.index("it")] = x[tokens.index("chain")] + rng.normal(0, 0.3, d)
    W = np.eye(d)
    return attention(x, W, W, W)
