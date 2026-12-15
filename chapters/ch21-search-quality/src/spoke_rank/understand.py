"""Understand the query before ranking: fix spelling, add synonyms, pick a route."""

from __future__ import annotations
import re
from collections import Counter
from spoke_embed.text import tokens

SYNONYMS = {  # customer words -> help-center words, from search logs
    "send back": "return",
    "money back": "refund",
    "ebike": "e-bike",
    "psi": "pressure",
    "falling off": "drops",
    "jump": "skip",
    "squeal": "squeaky",
    "monthly": "financing",
}


class Speller:
    """Peter Norvig's corrector, trained on the help center's own words."""

    def __init__(self, texts: list[str]):
        self.freq = Counter(
            w for t in texts for w in re.findall(r"[a-z]+", t.lower())
        )

    def _edits(self, w):
        letters = "abcdefghijklmnopqrstuvwxyz"
        splits = [(w[:i], w[i:]) for i in range(len(w) + 1)]
        return (
            {a + b[1:] for a, b in splits if b}
            | {a + b[1] + b[0] + b[2:] for a, b in splits if len(b) > 1}
            | {a + c + b[1:] for a, b in splits if b for c in letters}
            | {a + c + b for a, b in splits for c in letters}
        )

    def correct(self, word: str) -> str:
        if word in self.freq or len(word) < 4 or not word.isalpha():
            return word
        cands = [c for c in self._edits(word) if c in self.freq]
        return max(cands, key=self.freq.get) if cands else word

    def fix(self, query: str) -> str:
        return re.sub(
            r"[A-Za-z]+", lambda m: self.correct(m.group(0).lower()), query
        )


def expand(query: str) -> str:
    q = query.lower()
    extra = [v for k, v in SYNONYMS.items() if k in q]
    return query + (" " + " ".join(extra) if extra else "")


# --8<-- [start:route]
SKU = re.compile(r"\bSC-[A-Z]{2}-[0-9A-Z]+\b", re.I)
ORDER = re.compile(
    r"\b(my order|order #?\d+|where is my|cancel my|track(ing)? my)\b", re.I
)


def route(query: str) -> str:
    """Navigational, transactional or informational: three routes, three systems."""
    if SKU.search(query):
        return "lookup"  # (1) exact part number: keyword search, no model needed
    if ORDER.search(query):
        return "orders"  # (2) about *their* order: a tool call (Chapter 22)
    return "rag"  # (3) everything else: retrieve and answer


# --8<-- [end:route]
