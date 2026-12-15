"""Decontamination: drop training text that shares long n-grams with the
test set, so the test keeps measuring wording the model has not seen."""

from __future__ import annotations
import re


def grams(text: str, n: int) -> set[str]:
    w = re.sub(r"\d+", "0", re.sub(r"[^\w\s]", "", text.lower())).split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


# --8<-- [start:decontam]
def decontaminate(train, test_texts: list[str], n: int = 5):
    """Split train pairs into (clean, removed) by n-gram overlap with the test set."""
    banned = set().union(*(grams(t, n) for t in test_texts))  # (1) every test n-gram
    clean, removed = [], []
    for t, i in train:
        (removed if grams(t, n) & banned else clean).append((t, i))  # (2) any overlap is out
    return clean, removed
# --8<-- [end:decontam]
