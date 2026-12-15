"""The student: a much smaller transformer with a classification head.

It reads the ticket once and outputs eight scores, one per intent, where
the teacher scored each intent as text: one forward pass instead of eight."""

from __future__ import annotations
import numpy as np
from spoke_gpt.model import Config, hidden, init
from spoke_gpt.tensor import Tensor, no_grad, param
from spoke_tune.tickets import INTENTS

SMALL = Config(vocab=512, ctx=48, d=32, heads=2, layers=1)


def new_student(cfg: Config = SMALL, seed: int = 57) -> dict:
    p = init(cfg, seed)
    p["head"] = param(cfg.d, len(INTENTS), rng=np.random.default_rng(seed))
    p["head.b"] = param(len(INTENTS), scale=0)
    return p


def pad(tok, texts, ctx):
    X = np.zeros((len(texts), ctx), np.int64)
    M = np.zeros((len(texts), ctx), np.float32)
    for i, t in enumerate(texts):
        ids = tok.encode(t)[:ctx]
        X[i, :len(ids)], M[i, :len(ids)] = ids, 1
    return X, M


def logits(p, cfg, X, M) -> Tensor:
    h = hidden(p, X, cfg)
    pooled = (h * Tensor(M[..., None] / M.sum(1, keepdims=True)[..., None])).sum(axis=1)
    return pooled @ p["head"] + p["head.b"]


def predict(p, cfg, tok, tickets: list[str], bs: int = 128) -> list[str]:
    out = []
    with no_grad():
        for s in range(0, len(tickets), bs):
            out += list(logits(p, cfg, *pad(tok, tickets[s:s + bs], cfg.ctx)).data.argmax(1))
    return [INTENTS[i] for i in out]


def n_params(p) -> int:
    return sum(t.data.size for t in p.values())
