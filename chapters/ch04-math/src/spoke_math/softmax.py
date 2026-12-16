"""Scores to probabilities, and what temperature does to them."""

from __future__ import annotations

import numpy as np


# --8<-- [start:softmax]
def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    z = np.asarray(logits, dtype=float) / temperature
    z = z - z.max()                         # (1) same answer, no overflow for big scores
    e = np.exp(z)
    return e / e.sum()


def entropy_bits(p: np.ndarray) -> float:
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())  # (2) 0 bits: certain; log2(n) bits: a coin with n sides
# --8<-- [end:softmax]
