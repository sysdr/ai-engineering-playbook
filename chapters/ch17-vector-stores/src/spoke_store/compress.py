"""Shrink vectors: int8 scalar quantization, binary codes, Matryoshka truncation."""
from __future__ import annotations
import numpy as np


# --8<-- [start:quant]
def to_int8(v: np.ndarray) -> tuple[np.ndarray, float]:
    """4x smaller: map each float in [-scale, scale] to a whole number in [-127, 127]."""
    scale = float(np.abs(v).max())
    return np.round(v / scale * 127).astype(np.int8), scale


def to_binary(v: np.ndarray) -> np.ndarray:
    """32x smaller: keep only the sign of each dimension, packed 8 to a byte."""
    return np.packbits(v > 0, axis=-1)


def binary_search_rescored(q: np.ndarray, codes: np.ndarray, full: np.ndarray,
                           k: int = 10, oversample: int = 4) -> np.ndarray:
    qb = to_binary(q[None, :])[0]
    hamming = np.unpackbits(codes ^ qb, axis=1).sum(axis=1)   # (1) cheap: count differing bits
    shortlist = np.argsort(hamming)[: k * oversample]         # (2) keep 4x more than needed
    exact = full[shortlist] @ q                               # (3) rescore with full vectors
    return shortlist[np.argsort(-exact)[:k]]
# --8<-- [end:quant]


def truncate(v: np.ndarray, dims: int) -> np.ndarray:
    """Matryoshka truncation. Only valid for models trained for it (check the model card)."""
    t = v[:, :dims]
    return t / np.linalg.norm(t, axis=1, keepdims=True)


def memory_mb(n: int, dims: int, kind: str = "float32") -> float:
    per = {"float32": dims * 4, "int8": dims, "binary": dims / 8}[kind]
    return n * per / 1e6
