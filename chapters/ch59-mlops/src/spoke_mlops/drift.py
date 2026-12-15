"""Drift: is this week's traffic still the traffic the model was built for?

No labels needed. Compare distributions the model produces on its own:
which intents it predicts and how confident it is."""

from __future__ import annotations
import numpy as np


# --8<-- [start:psi]
def psi(expected: np.ndarray, actual: np.ndarray, eps: float = 1e-3) -> float:
    """Population stability index between two histograms (counts or shares)."""
    e = expected / expected.sum() + eps
    a = actual / actual.sum() + eps
    return float(((a - e) * np.log(a / e)).sum())  # 0.1 worth a look, 0.25 act


def histogram(values: np.ndarray, edges: np.ndarray) -> np.ndarray:
    return np.histogram(values, bins=edges)[0].astype(float)
# --8<-- [end:psi]


def status(x: float) -> str:
    return "ok" if x < 0.1 else ("watch" if x < 0.25 else "ALERT")
