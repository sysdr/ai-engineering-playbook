"""LoRA: freeze the model, learn a small low-rank change to a few matrices.

W stays fixed; the layer computes x @ W + (x @ A) @ B * scale, where A is
d x r and B is r x d with r tiny. B starts at zero, so training starts from
exactly the base model."""

from __future__ import annotations
import numpy as np
from spoke_gpt.tensor import Tensor


# --8<-- [start:lora]
def attach(p: dict, targets=("q", "v"), r: int = 4, alpha: float = 8.0,
           seed: int = 53) -> dict:
    rng = np.random.default_rng(seed)
    for t in p.values():
        t.requires_grad = False  # (1) the base model is frozen
    for name in [k for k in list(p) if k.count(".") == 1 and k.split(".")[1] in targets]:
        d_in, d_out = p[name].shape
        p[name + ".A"] = Tensor(rng.normal(0, d_in**-0.5, (d_in, r)), requires_grad=True)
        p[name + ".B"] = Tensor(np.zeros((r, d_out)), requires_grad=True)  # (2) starts as "no change"
        p[name + ".scale"] = Tensor(np.array(alpha / r))  # (3) alpha / r keeps the step size steady
    return p
# --8<-- [end:lora]


def merge(p: dict) -> dict:
    """Fold each adapter into its matrix: same outputs, no extra cost at serving time."""
    for name in [k[:-2] for k in list(p) if k.endswith(".A")]:
        a, b, s = (p.pop(name + x).data for x in (".A", ".B", ".scale"))
        p[name] = Tensor(p[name].data + a @ b * s)
    return p


def adapter(p: dict) -> dict[str, np.ndarray]:
    return {k: t.data for k, t in p.items() if k.endswith((".A", ".B", ".scale"))}
