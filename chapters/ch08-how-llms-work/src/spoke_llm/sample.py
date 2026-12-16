"""A bigram language model: predict the next token from the current one, then sample.

It is the smallest model that does what an LLM does, so it shows exactly what
temperature, top-p and greedy decoding change, and what they cannot fix."""

from __future__ import annotations

import numpy as np

from .tokens import Tokenizer


def bigram_counts(ids: list[int], vocab: int) -> np.ndarray:
    counts = np.full((vocab, vocab), 0.01)                 # light smoothing: nothing is impossible
    np.add.at(counts, (ids[:-1], ids[1:]), 1)
    return counts


# --8<-- [start:sample]
def next_token(logits: np.ndarray, rng: np.random.Generator, temperature: float = 1.0,
               top_p: float = 1.0) -> int:
    if temperature == 0:
        return int(logits.argmax())                         # (1) greedy: always the top token
    z = logits / temperature
    p = np.exp(z - z.max())
    p /= p.sum()
    order = np.argsort(-p)
    keep = order[: int(np.searchsorted(np.cumsum(p[order]), top_p) + 1)]   # (2) nucleus
    q = np.zeros_like(p)
    q[keep] = p[keep]
    return int(rng.choice(len(p), p=q / q.sum()))           # (3) a random draw, every time


def generate(tok: Tokenizer, counts: np.ndarray, prompt: str, n: int = 30, seed: int = 0,
             **kw) -> str:
    rng = np.random.default_rng(seed)
    ids = tok.encode(prompt)
    logprobs = np.log(counts / counts.sum(axis=1, keepdims=True))
    for _ in range(n):
        ids.append(next_token(logprobs[ids[-1]], rng, **kw))   # (4) append and repeat
    return tok.decode(ids)
# --8<-- [end:sample]


def distinct_ratio(text: str) -> float:
    words = text.split()
    return len(set(words)) / max(1, len(words))


def junk_share(text: str) -> float:
    """Share of characters that are broken bytes or control characters."""
    bad = sum(1 for c in text if c == "�" or (ord(c) < 32 and c not in "\n\t"))
    return bad / max(1, len(text))


def printable(text: str) -> str:
    return "".join("·" if c == "�" or (ord(c) < 32 and c not in "\n") else c
                   for c in text).replace("\n", " ⏎ ")
