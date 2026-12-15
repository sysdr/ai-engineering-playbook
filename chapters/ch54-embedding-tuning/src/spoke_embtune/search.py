"""Score search on Chapter 16's labeled questions: recall@3 and MRR."""

from __future__ import annotations
import numpy as np
from spoke_embed.corpus import load_questions
from spoke_embed.metrics import mrr, recall_at_k
from .encoder import embed


def rank_docs(p, cfg, tok, chunks, questions: list[str]) -> list[list[str]]:
    cv = embed(p, cfg, tok, [c for _, c in chunks])
    qv = embed(p, cfg, tok, questions)
    out = []
    for v in qv:
        seen: dict[str, None] = {}
        for j in np.argsort(-(cv @ v)):  # a doc ranks by its best chunk
            seen.setdefault(chunks[j][0])
        out.append(list(seen))
    return out


def rrf(*rankings: list[str], k: int = 60) -> list[str]:
    """Reciprocal rank fusion: add 1 / (k + rank) across rankers."""
    score: dict[str, float] = {}
    for r in rankings:
        for i, d in enumerate(r):
            score[d] = score.get(d, 0) + 1 / (k + i + 1)
    return sorted(score, key=score.get, reverse=True)


def score(ranked: list[list[str]]) -> tuple[float, float, float]:
    qs = load_questions()
    res = {q["id"]: r for q, r in zip(qs, ranked)}
    gold = {q["id"]: set(q["gold"]) for q in qs}
    return recall_at_k(res, gold, 1), recall_at_k(res, gold, 3), mrr(res, gold)
