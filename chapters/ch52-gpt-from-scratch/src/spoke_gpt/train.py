"""Pretraining: predict the next token, nudge every weight to make the right
token a little more likely, and repeat a few thousand times."""

from __future__ import annotations
import math
import time
import numpy as np
from .model import Config, forward
from .tensor import Tensor, cross_entropy, no_grad


class AdamW:
    def __init__(self, params: list[Tensor], lr=3e-3, betas=(0.9, 0.95), wd=0.01):
        self.ps, self.lr, self.b, self.wd, self.t = params, lr, betas, wd, 0
        self.m = [np.zeros_like(p.data) for p in params]
        self.v = [np.zeros_like(p.data) for p in params]

    def step(self, lr: float, clip: float = 1.0):
        self.t += 1
        norm = math.sqrt(sum(float((p.grad**2).sum()) for p in self.ps if p.grad is not None))
        k = min(1.0, clip / (norm + 1e-6))  # gradient clipping keeps one bad batch from wrecking training
        b1, b2 = self.b
        for p, m, v in zip(self.ps, self.m, self.v):
            if p.grad is None:
                continue
            g = p.grad * k
            m[:] = b1 * m + (1 - b1) * g
            v[:] = b2 * v + (1 - b2) * g * g
            mh, vh = m / (1 - b1**self.t), v / (1 - b2**self.t)
            decay = self.wd if p.data.ndim == 2 else 0.0
            p.data -= lr * (mh / (np.sqrt(vh) + 1e-8) + decay * p.data)
            p.grad = None
        return norm


def batches(tokens: np.ndarray, ctx: int, bs: int, rng: np.random.Generator):
    while True:
        starts = rng.integers(0, len(tokens) - ctx - 1, bs)
        x = np.stack([tokens[s : s + ctx] for s in starts])
        y = np.stack([tokens[s + 1 : s + ctx + 1] for s in starts])
        yield x, y


def schedule(step: int, total: int, peak: float, warmup: int = 100) -> float:
    if step < warmup:
        return peak * (step + 1) / warmup
    return peak * 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, total - warmup)))


def evaluate(p, cfg: Config, tokens: np.ndarray, n: int = 16, bs: int = 16) -> float:
    it = batches(tokens, cfg.ctx, bs, np.random.default_rng(0))
    with no_grad():
        return float(np.mean([_loss(p, cfg, next(it)) for _ in range(n)]))


def _loss(p, cfg, xy):
    x, y = xy
    return float(cross_entropy(forward(p, x, cfg), y).data)


# --8<-- [start:train]
def pretrain(p, cfg: Config, train: np.ndarray, val: np.ndarray, steps: int = 600,
             bs: int = 16, lr: float = 3e-3, log_every: int = 100, seed: int = 52,
             on_log=print):
    rng = np.random.default_rng(seed)
    opt = AdamW([t for t in p.values() if t.requires_grad], lr=lr)
    data, history, t0 = batches(train, cfg.ctx, bs, rng), [], time.time()
    best = (float("inf"), None)
    for step in range(steps):
        x, y = next(data)
        loss = cross_entropy(forward(p, x, cfg), y)  # (1) how surprised was the model?
        loss.backward()  # (2) which way should each weight move?
        opt.step(schedule(step, steps, lr))  # (3) move it a little
        if step % log_every == 0 or step == steps - 1:
            v = evaluate(p, cfg, val)
            history.append((step, float(loss.data), v, time.time() - t0))
            on_log(history[-1])
            if v < best[0]:  # (4) keep the weights from the best step on unseen text
                best = (v, {k: t.data.copy() for k, t in p.items()})
    for k, t in p.items():
        t.data = best[1][k]
    return history
# --8<-- [end:train]
