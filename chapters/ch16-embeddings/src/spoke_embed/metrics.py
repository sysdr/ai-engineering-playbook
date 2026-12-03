"""Retrieval metrics that need no model call."""

from __future__ import annotations
import math


def recall_at_k(
    results: dict[str, list[str]], gold: dict[str, set[str]], k: int = 10
) -> float:
    """Share of questions with at least one correct doc in the top k."""
    return sum(
        any(d in gold[q] for d in results.get(q, [])[:k]) for q in gold
    ) / len(gold)


def mrr(results: dict[str, list[str]], gold: dict[str, set[str]]) -> float:
    total = 0.0
    for q, rel in gold.items():
        total += next(
            (1 / r for r, d in enumerate(results.get(q, []), 1) if d in rel), 0.0
        )
    return total / len(gold)


# --8<-- [start:ndcg]
def ndcg_at_k(ranked: list[str], grades: dict[str, int], k: int = 10) -> float:
    """Graded relevance: 3 perfect, 2 good, 1 related, 0 bad."""
    dcg = sum(
        (2 ** grades.get(d, 0) - 1) / math.log2(i + 2)
        for i, d in enumerate(ranked[:k])
    )
    ideal = sorted(grades.values(), reverse=True)[:k]
    idcg = sum((2**g - 1) / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


# --8<-- [end:ndcg]
