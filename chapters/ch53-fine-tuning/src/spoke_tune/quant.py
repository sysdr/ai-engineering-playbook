"""4-bit weights for QLoRA: store the frozen base in int4, train LoRA on top.

Each group of 32 weights shares one scale, so a single large weight only
costs precision in its own group."""

from __future__ import annotations
import numpy as np


# --8<-- [start:int4]
def quantize(w: np.ndarray, group: int = 32) -> tuple[np.ndarray, np.ndarray]:
    flat = w.reshape(-1, group)
    scale = np.abs(flat).max(axis=1, keepdims=True) / 7 + 1e-12  # (1) one scale per group
    q = np.clip(np.round(flat / scale), -8, 7).astype(np.int8)  # (2) 16 levels: -8..7
    return q, scale.astype(np.float16)


def dequantize(q: np.ndarray, scale: np.ndarray, shape) -> np.ndarray:
    return (q * scale.astype(np.float32)).reshape(shape)  # (3) back to floats for the matmul
# --8<-- [end:int4]


def quantize_model(p: dict, group: int = 32) -> dict:
    """Replace every frozen matrix with its int4 round trip; report the bytes."""
    fp32 = int4 = err = 0
    for k, t in p.items():
        if t.data.ndim == 2 and not k.endswith((".A", ".B")):
            q, s = quantize(t.data, group)
            new = dequantize(q, s, t.shape)
            err = max(err, float(np.abs(new - t.data).max() / np.abs(t.data).max()))
            fp32 += t.data.size * 4
            int4 += t.data.size // 2 + s.size * 2  # two weights per byte, plus fp16 scales
            t.data = new.astype(t.data.dtype)
    return {"fp32_bytes": fp32, "int4_bytes": int4, "max_rel_error": err}
