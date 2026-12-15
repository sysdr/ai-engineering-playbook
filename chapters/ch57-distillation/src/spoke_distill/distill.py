"""Train the student on the teacher's answers: hard labels or soft ones."""

from __future__ import annotations
import time
import numpy as np
from spoke_gpt.tensor import cross_entropy, soft_cross_entropy
from spoke_gpt.train import AdamW, schedule
from spoke_tune.router import scores
from .student import logits, pad


def teacher_probs(p, cfg, tok, tickets: list[str], T: float = 2.0) -> np.ndarray:
    """The teacher's belief over the eight intents, softened by temperature T."""
    s = scores(p, cfg, tok, tickets) / T
    e = np.exp(s - s.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


# --8<-- [start:distill]
def train_student(p, cfg, tok, tickets: list[str], targets: np.ndarray, soft: bool,
                  T: float = 2.0, steps: int = 600, bs: int = 64, lr: float = 3e-3,
                  seed: int = 57):
    """targets: (N, 8) probabilities if soft, else (N,) intent indices."""
    rng, t0 = np.random.default_rng(seed), time.time()
    X, M = pad(tok, tickets, cfg.ctx)
    opt = AdamW(list(p.values()), lr=lr)
    for step in range(steps):
        i = rng.integers(0, len(X), bs)
        z = logits(p, cfg, X[i], M[i]).reshape(1, bs, -1)
        if soft:  # (1) match the teacher's whole distribution, softened
            loss = soft_cross_entropy(z * (1.0 / T), targets[i][None]) * (T * T)  # (2) T^2 keeps gradients sized
        else:  # (3) match only the teacher's top answer
            loss = cross_entropy(z, targets[i][None])
        loss.backward()
        opt.step(schedule(step, steps, lr, warmup=30))
    return time.time() - t0
# --8<-- [end:distill]
