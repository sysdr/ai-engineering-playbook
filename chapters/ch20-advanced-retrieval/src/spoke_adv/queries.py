"""Fix the question before you search: rewrite, decompose, or search with a guessed answer."""

from __future__ import annotations
import json
from playbook import llm
from spoke_rag.hybrid import reciprocal_rank_fusion

# --8<-- [start:decompose]
DECOMPOSE = """You help search a bike shop's help center.
Split the customer's message into 1 to 3 standalone search queries, one per
thing they need to know. Use the words a help article would use.
Reply with a JSON list of strings and nothing else."""


def multi_query(
    question: str, retriever, groups: list[str], k: int = 5, model: str = "fast"
):
    try:
        queries = json.loads(
            llm.complete(model, DECOMPOSE, question, max_tokens=120).text
        )[:3]
    except (json.JSONDecodeError, TypeError):
        queries = []  # (1) a bad rewrite must never break search
    queries = [question] + [q for q in queries if isinstance(q, str)]
    runs = [retriever.retrieve(q, groups, k=20)[0] for q in queries]
    by_id = {c.id: c for run in runs for c in run}
    fused = reciprocal_rank_fusion(
        [[c.id for c in run] for run in runs], top_n=k
    )  # (2)
    return [by_id[i] for i in fused], queries


# --8<-- [end:decompose]


HYDE = """Write the paragraph from a bike shop's help center that would answer this
question. Make up plausible details; it is only used to search. 3 sentences."""


def hyde(
    question: str, retriever, groups: list[str], k: int = 5, model: str = "fast"
):
    """Search with a hypothetical answer: answers look more like documents than questions do."""
    guess = llm.complete(
        model, HYDE, question, max_tokens=150, temperature=0.3
    ).text
    return retriever.retrieve(f"{question}\n{guess}", groups, k=k)[0]
