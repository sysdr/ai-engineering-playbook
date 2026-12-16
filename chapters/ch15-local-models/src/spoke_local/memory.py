"""Will it fit? Memory for a local model is its weights plus the KV cache for the context you use."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Shape:
    name: str
    params_b: float       # billions of parameters
    layers: int
    kv_heads: int         # grouped-query attention: fewer key/value heads than query heads
    head_dim: int


# Typical shapes of current open-weight dense models at each size.
SHAPES = [Shape("3B", 3.2, 28, 8, 128), Shape("8B", 8.0, 32, 8, 128), Shape("14B", 14.8, 48, 8, 128),
          Shape("32B", 32.8, 64, 8, 128), Shape("70B", 70.6, 80, 8, 128)]


# --8<-- [start:memory]
def memory_gb(s: Shape, bits: int, context: int, users: int = 1) -> dict:
    weights = s.params_b * 1e9 * bits / 8 * 1.05 / 1e9            # (1) +5% for embeddings, scales
    kv_per_token = 2 * s.layers * s.kv_heads * s.head_dim * 2       # (2) K and V, 16-bit
    kv = kv_per_token * context * users / 1e9                       # (3) grows with every token
    runtime = 0.8                                                   # (4) buffers, runtime, OS slack
    return {"weights": weights, "kv": kv, "total": weights + kv + runtime}
# --8<-- [end:memory]


def table(context: int = 8192, budgets=(8, 16, 24, 48, 80)) -> list[dict]:
    rows = []
    for s in SHAPES:
        for bits in (4, 8, 16):
            m = memory_gb(s, bits, context)
            fits = next((b for b in budgets if m["total"] <= b), None)
            rows.append({"model": s.name, "bits": bits, **m, "fits": fits})
    return rows
