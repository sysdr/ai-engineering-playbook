"""Contrastive tuning: pull each query toward its doc, push it from the rest."""

from __future__ import annotations
import collections
import time
import numpy as np
from spoke_gpt.train import AdamW, schedule
from .encoder import embed, encode, info_nce, pad


def hard_negatives(p, cfg, tok, pairs, chunks) -> list[str]:
    """For each query, the chunk the *untuned* model likes best from a wrong doc."""
    qv = embed(p, cfg, tok, [q for q, _ in pairs])
    cv = embed(p, cfg, tok, [c for _, c in chunks])
    out = []
    for v, (_, doc) in zip(qv, pairs):
        order = np.argsort(-(cv @ v))
        out.append(next(chunks[j][1] for j in order if chunks[j][0] != doc))
    return out


# --8<-- [start:tune]
def tune(p, cfg, tok, pairs, chunks, steps: int = 300, bs: int = 32, hard: bool = False,
         lr: float = 1e-3, seed: int = 54) -> float:
    rng, t0 = np.random.default_rng(seed), time.time()
    by_doc = collections.defaultdict(list)
    for doc, text in chunks:
        by_doc[doc].append(text)
    by_query = collections.defaultdict(list)
    for i, (_, doc) in enumerate(pairs):
        by_query[doc].append(i)
    negs = hard_negatives(p, cfg, tok, pairs, chunks) if hard else None
    opt, docs = AdamW([t for t in p.values() if t.requires_grad], lr=lr), sorted(by_query)
    for step in range(steps):
        batch = rng.choice(docs, bs, replace=False)  # (1) one query per doc: no false negatives
        idx = [rng.choice(by_query[d]) for d in batch]
        pos = [rng.choice(by_doc[d]) for d in batch]  # (2) any chunk of the right doc
        extra = [negs[i] for i in idx] if hard else []  # (3) near misses the model must separate
        q = encode(p, cfg, *pad(tok, [pairs[i][0] for i in idx], cfg.ctx))
        d = encode(p, cfg, *pad(tok, pos + extra, cfg.ctx))
        info_nce(q, d).backward()
        opt.step(schedule(step, steps, lr, warmup=20))
    return time.time() - t0
# --8<-- [end:tune]
