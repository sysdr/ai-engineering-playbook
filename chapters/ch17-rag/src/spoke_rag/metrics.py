"""Retrieval metrics. Measure retrieval before you judge answers."""
# --8<-- [start:recall]
def recall_at_k(results: dict[str, list[str]],
                gold: dict[str, set[str]], k: int = 5) -> float:
    """Share of questions whose top-k results contain a correct doc."""
    hits = 0
    for qid, relevant in gold.items():
        top_k = results.get(qid, [])[:k]
        hits += any(doc_id in relevant for doc_id in top_k)
    return hits / len(gold)
# --8<-- [end:recall]

def mrr(results: dict[str, list[str]], gold: dict[str, set[str]]) -> float:
    total = 0.0
    for qid, relevant in gold.items():
        for rank, doc_id in enumerate(results.get(qid, []), start=1):
            if doc_id in relevant:
                total += 1 / rank
                break
    return total / len(gold)
