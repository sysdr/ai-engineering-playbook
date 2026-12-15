"""Train the image side to talk to a frozen language model, then
optionally let the language model adapt too (with LoRA)."""

from __future__ import annotations
import time
import numpy as np
from spoke_gpt.train import AdamW, schedule
from .vlm import N_PATCHES, lm_loss, text_arrays


def train(p, enc, cfg, tok, imgs, labels, steps: int = 400, bs: int = 32, lr: float = 3e-3,
          seed: int = 61) -> float:
    rng, t0 = np.random.default_rng(seed), time.time()
    X, Y, M = text_arrays(tok, labels, cfg.ctx - N_PATCHES)
    params = [t for t in list(enc.values()) + list(p.values()) if t.requires_grad]
    opt = AdamW(params, lr=lr)
    for step in range(steps):
        i = rng.integers(0, len(imgs), bs)
        lm_loss(p, enc, cfg, imgs[i], X[i], Y[i], M[i]).backward()
        opt.step(schedule(step, steps, lr, warmup=30))
    return time.time() - t0
