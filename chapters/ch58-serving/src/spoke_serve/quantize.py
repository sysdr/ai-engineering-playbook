"""Weight-only int8: one scale per output column, weights stored as int8."""

from __future__ import annotations
import numpy as np


# --8<-- [start:int8]
def int8(w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    scale = np.abs(w).max(axis=0, keepdims=True) / 127 + 1e-12  # (1) per output column
    return np.round(w / scale).astype(np.int8), scale.astype(np.float32)


def quantize_model(p: dict, bits: int = 8) -> int:
    """Round-trip every matrix through int8 (or int4); return bytes stored."""
    from spoke_tune.quant import dequantize, quantize
    stored = 0
    for t in p.values():
        if t.data.ndim != 2:
            stored += t.data.size * 4
        elif bits == 8:
            q, s = int8(t.data)
            t.data, stored = (q * s).astype(np.float32), stored + q.size + s.size * 4
        else:  # (2) Chapter 53's int4, groups of 32
            q, s = quantize(t.data)
            t.data, stored = dequantize(q, s, t.shape), stored + q.size // 2 + s.size * 2
    return stored
# --8<-- [end:int8]
