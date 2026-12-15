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


def chars(text: str, n: int = 4) -> set[str]:
    t = re.sub(r"\d+", "0", re.sub(r"\s+", " ", text.lower()))
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def fuzzy_decontaminate(train, test_texts: list[str], threshold: float = 0.5):
    """Also drop training text that shares most of its character 4-grams with
    a test text. A typo breaks a word n-gram but only a few character ones."""
    test = [chars(t) for t in test_texts]
    clean, removed = [], []
    for t, i in train:
        s = chars(t)
        hit = any(len(s & x) / len(s | x) >= threshold for x in test)
        (removed if hit else clean).append((t, i))
    return clean, removed
