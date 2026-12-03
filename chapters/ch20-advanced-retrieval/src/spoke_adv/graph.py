"""A small entity graph: documents linked through the things they mention."""

from __future__ import annotations
import re
from collections import defaultdict

MODELS = [
    "Amp City",
    "Amp Cargo",
    "Amp Trail",
    "Amp Speed",
    "Cadence",
    "Drift",
    "Switchback",
    "Commute",
    "Sprout",
]
PATTERNS = [r"\bSC-[A-Z]{2}-[0-9A-Z]+\b", r"\bClass [123]\b", r"\b\d+ Nm\b"]


# --8<-- [start:graph]
def entities(text: str) -> set[str]:
    found = {m.group(0) for p in PATTERNS for m in re.finditer(p, text)}
    for name in MODELS:  # (1) "Amp" alone is not "Amp Trail"
        if re.search(rf"\b{name}\b", text):
            found.add(name)
    if {"Amp City", "Amp Cargo", "Amp Trail", "Amp Speed"} & found:
        found.discard("Amp")
    return found


class EntityGraph:
    def __init__(self, docs):
        self.docs_of = defaultdict(set)  # entity -> documents
        for d in docs:
            for e in entities(d.title + "\n" + d.text):
                self.docs_of[e].add(d.id)

    def expand(
        self, question: str, seed_ids: list[str], k: int = 10
    ) -> list[str]:
        """Docs sharing an entity with the question first, then the seeds."""
        q_ents = entities(question)
        linked = (
            set().union(*(self.docs_of[e] for e in q_ents)) if q_ents else set()
        )
        hits = {
            d: sum(d in self.docs_of[e] for e in q_ents) for d in linked
        }  # (2) more shared, higher
        ranked = sorted(
            hits,
            key=lambda d: (-hits[d], seed_ids.index(d) if d in seed_ids else 999),
        )
        return (ranked + [s for s in seed_ids if s not in hits])[:k]


# --8<-- [end:graph]
