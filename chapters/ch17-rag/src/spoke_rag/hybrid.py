"""Hybrid retrieval: keyword and vector rankings fused with RRF."""
# --8<-- [start:rrf]
def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60,
                           top_n: int = 20) -> list[str]:
    """Merge ranked lists of ids. Rank matters, raw scores do not."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)[:top_n]
# --8<-- [end:rrf]
