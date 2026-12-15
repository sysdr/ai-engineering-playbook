"""Text as vectors of word counts, and cosine similarity between them."""

from __future__ import annotations

import re

import numpy as np

from playbook.data import spoke_data

STOP = set("a an and are as at be by can for from has have how i if in is it its my of on or "
           "our so that the this to up we what when with you your".split())


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP]


def articles() -> dict[str, str]:
    out = {}
    for p in sorted((spoke_data() / "help").glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        if "audience: public" in head:
            out[p.stem] = body
    return out


# --8<-- [start:cosine]
def vocabulary(docs: list[str]) -> dict[str, int]:
    vocab = sorted({w for d in docs for w in words(d)})
    return {w: i for i, w in enumerate(vocab)}


def bag_of_words(text: str, vocab: dict[str, int]) -> np.ndarray:
    v = np.zeros(len(vocab))
    for w in words(text):
        if w in vocab:
            v[vocab[w]] += 1                    # (1) one dimension per word in the vocabulary
    return v


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / denom) if denom else 0.0   # (2) angle only: length is divided out


def rank(query: str, docs: dict[str, str]) -> list[tuple[str, float]]:
    vocab = vocabulary(list(docs.values()))
    M = np.stack([bag_of_words(d, vocab) for d in docs.values()])   # (3) one row per document
    q = bag_of_words(query, vocab)
    scores = M @ q / (np.linalg.norm(M, axis=1) * (np.linalg.norm(q) or 1))
    return sorted(zip(docs, scores.round(3)), key=lambda x: -x[1])
# --8<-- [end:cosine]
