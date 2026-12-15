"""Read the model's mind with the simplest tools that work.

A probe is a linear classifier trained on the model's internal vectors. If
a straight line can separate refund tickets from order tickets at layer 1,
the model has already worked out the difference by layer 1."""

from __future__ import annotations
import numpy as np
from spoke_gpt.model import forward
from spoke_gpt.tensor import layernorm, no_grad, Tensor
from spoke_tune.router import prompt
from spoke_tune.tickets import INTENTS


def residuals(p, cfg, tok, texts: list[str], steer=None) -> dict[str, np.ndarray]:
    """Residual stream after each layer, at the last prompt token ("Intent:")."""
    out: dict[str, list] = {}
    with no_grad():
        for t in texts:
            ids = tok.encode(prompt(t))[-cfg.ctx:]
            keep: dict = {}
            forward(p, np.array([ids]), cfg, keep=keep, steer=steer)
            out.setdefault("embedding", []).append(p["wte"].data[ids[-1]] + p["wpe"].data[len(ids) - 1])
            for i in range(cfg.layers):
                out.setdefault(f"layer {i}", []).append(keep[f"resid{i}"][0, -1])
    return {k: np.array(v) for k, v in out.items()}


# --8<-- [start:probe]
def train_probe(X: np.ndarray, y: np.ndarray, steps: int = 300,
                lr: float = 0.5) -> np.ndarray:
    """Multinomial logistic regression, plain gradient descent."""
    mu, sd = X.mean(0), X.std(0) + 1e-6
    Xs = np.hstack([(X - mu) / sd, np.ones((len(X), 1))])  # (1) standardize, add a bias column
    W = np.zeros((Xs.shape[1], len(INTENTS)))
    Y = np.eye(len(INTENTS))[y]
    for _ in range(steps):
        z = Xs @ W
        pr = np.exp(z - z.max(1, keepdims=True)); pr /= pr.sum(1, keepdims=True)
        W -= lr * Xs.T @ (pr - Y) / len(X)  # (2) the gradient of cross-entropy
    return np.vstack([W[:-1] / sd[:, None], W[-1] - (mu / sd) @ W[:-1]])  # (3) undo the scaling


def probe_accuracy(W: np.ndarray, X: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean((np.hstack([X, np.ones((len(X), 1))]) @ W).argmax(1) == y))
# --8<-- [end:probe]


# --8<-- [start:lens]
def first_tokens(tok) -> np.ndarray:
    """Each intent's first token. (returns and refund share " re".)"""
    return np.array([tok.encode(f" {i}")[0] for i in INTENTS])


def logit_lens(p, cfg, tok, resid: np.ndarray) -> np.ndarray:
    """Decode a middle layer as if it were the last: final norm, then the output head.
    Returns the intent first-token it would say now."""
    cand = np.unique(first_tokens(tok))
    with no_grad():
        h = layernorm(Tensor(resid), p["lnf.w"], p["lnf.b"]).data
    return cand[(h @ p["wte"].data[cand].T).argmax(1)]
# --8<-- [end:lens]


def steering_vector(res_a: np.ndarray, res_b: np.ndarray) -> np.ndarray:
    """The direction from intent B's tickets to intent A's, at one layer."""
    return res_a.mean(0) - res_b.mean(0)
