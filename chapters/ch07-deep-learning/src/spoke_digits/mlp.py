"""A two-layer network in NumPy: forward pass, backward pass, and the training loop.

Every deep learning framework automates exactly these steps. Writing them once by hand
is how you learn what a loss curve, a learning rate and overfitting really are."""

from __future__ import annotations

import numpy as np
from sklearn.datasets import load_digits


def data(seed: int = 0):
    """1,797 8x8 handwritten digits, split 60/20/20 into train, validation and test."""
    X, y = load_digits(return_X_y=True)
    X = X / 16.0                                   # pixel values 0..16 -> 0..1
    idx = np.random.default_rng(seed).permutation(len(X))
    a, b = int(0.6 * len(X)), int(0.8 * len(X))
    return (X[idx[:a]], y[idx[:a]]), (X[idx[a:b]], y[idx[a:b]]), (X[idx[b:]], y[idx[b:]])


# --8<-- [start:net]
def init(sizes=(64, 64, 10), seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, np.sqrt(2 / sizes[0]), sizes[:2]), "b1": np.zeros(sizes[1]),
            "W2": rng.normal(0, np.sqrt(2 / sizes[1]), sizes[1:]), "b2": np.zeros(sizes[2])}


def forward(p: dict, X: np.ndarray):
    h = np.maximum(0, X @ p["W1"] + p["b1"])        # (1) hidden layer: weighted sums, then ReLU
    z = h @ p["W2"] + p["b2"]                        # (2) ten scores, one per digit
    z = z - z.max(axis=1, keepdims=True)
    probs = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
    return h, probs


def backward(p: dict, X, y, h, probs) -> dict:
    n = len(X)
    dz = probs.copy()
    dz[np.arange(n), y] -= 1                         # (3) softmax + cross-entropy: p - onehot
    dz /= n
    dh = (dz @ p["W2"].T) * (h > 0)                  # (4) the chain rule, back through ReLU
    return {"W2": h.T @ dz, "b2": dz.sum(0), "W1": X.T @ dh, "b1": dh.sum(0)}
# --8<-- [end:net]


def loss_acc(p, X, y) -> tuple[float, float]:
    _, probs = forward(p, X)
    return float(-np.log(probs[np.arange(len(y)), y] + 1e-12).mean()), float((probs.argmax(1) == y).mean())


# --8<-- [start:train]
def train(train_xy, val_xy, epochs: int = 60, lr: float = 0.1, batch: int = 32,
          hidden: int = 64, patience: int = 8, seed: int = 0):
    (X, y), (Xv, yv) = train_xy, val_xy
    p = init((64, hidden, 10), seed)
    rng = np.random.default_rng(seed)
    best, best_p, waited, curve = np.inf, p, 0, []
    for epoch in range(epochs):
        for idx in np.array_split(rng.permutation(len(X)), max(1, len(X) // batch)):  # (1)
            h, probs = forward(p, X[idx])
            g = backward(p, X[idx], y[idx], h, probs)
            p = {k: p[k] - lr * g[k] for k in p}                                         # (2)
        tr, va = loss_acc(p, X, y), loss_acc(p, Xv, yv)
        curve.append((epoch, tr[0], va[0], va[1]))
        if va[0] < best:
            best, best_p, waited = va[0], p, 0           # (3) keep the best weights, not the last
        else:
            waited += 1
            if waited >= patience:                       # (4) early stopping
                break
    return best_p, curve
# --8<-- [end:train]
