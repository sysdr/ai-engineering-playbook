"""Supervised fine-tuning: the pretraining loop, pointed at labeled examples
and with the loss counted only on the answer."""

from __future__ import annotations
import time
import numpy as np
from spoke_gpt.model import Config, forward
from spoke_gpt.tensor import cross_entropy
from spoke_gpt.train import AdamW, schedule
from .router import build


# --8<-- [start:sft]
def sft(p, cfg: Config, tok, pairs, steps: int = 300, bs: int = 32, lr: float = 3e-3,
        seed: int = 53) -> float:
    X, Y, M = build(tok, pairs, cfg.ctx)
    trainable = [t for t in p.values() if t.requires_grad]  # (1) LoRA leaves only A and B here
    opt, rng, t0 = AdamW(trainable, lr=lr), np.random.default_rng(seed), time.time()
    for step in range(steps):
        i = rng.integers(0, len(X), bs)
        loss = cross_entropy(forward(p, X[i], cfg), Y[i], M[i])  # (2) masked: answer tokens only
        loss.backward()
        opt.step(schedule(step, steps, lr, warmup=20))
    return time.time() - t0
# --8<-- [end:sft]


def trainable_params(p) -> int:
    return sum(t.data.size for t in p.values() if t.requires_grad)
