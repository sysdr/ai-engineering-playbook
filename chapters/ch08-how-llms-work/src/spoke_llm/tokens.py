"""A byte-level BPE tokenizer, trained on the shop's own text, used to see what tokens cost."""

from __future__ import annotations

import collections
import functools
import re

SPLIT = re.compile(r" ?[A-Za-z]+| ?\d| ?[^\sA-Za-z\d]+|\s+")


# --8<-- [start:bpe]
def train(text: str, vocab_size: int = 800) -> list[tuple[int, int]]:
    words = collections.Counter(SPLIT.findall(text))       # (1) words never merge across spaces
    seqs = {w: list(w.encode()) for w in words}             # (2) start from the 256 byte values
    merges = []
    for new_id in range(256, vocab_size):
        pairs = collections.Counter()
        for w, s in seqs.items():
            for pair in zip(s, s[1:]):
                pairs[pair] += words[w]
        if not pairs:
            break
        best = max(pairs, key=pairs.get)                    # (3) the most frequent pair becomes a token
        merges.append(best)
        seqs = {w: merge(s, best, new_id) for w, s in seqs.items()}
    return merges


def merge(seq: list[int], pair: tuple[int, int], new_id: int) -> list[int]:
    out, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and (seq[i], seq[i + 1]) == pair:
            out.append(new_id)
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return out
# --8<-- [end:bpe]


class Tokenizer:
    def __init__(self, merges: list[tuple[int, int]]):
        self.rank = {m: 256 + i for i, m in enumerate(merges)}
        self.piece = {i: bytes([i]) for i in range(256)}
        for (a, b), i in self.rank.items():
            self.piece[i] = self.piece[a] + self.piece[b]

    @functools.lru_cache(maxsize=None)
    def _word(self, w: str) -> tuple[int, ...]:
        seq = list(w.encode())
        while len(seq) > 1:
            pair = min(zip(seq, seq[1:]), key=lambda p: self.rank.get(p, 1 << 30))
            if pair not in self.rank:
                break
            seq = merge(seq, pair, self.rank[pair])
        return tuple(seq)

    def encode(self, text: str) -> list[int]:
        return [t for w in SPLIT.findall(text) for t in self._word(w)]

    def decode(self, ids: list[int]) -> str:
        return b"".join(self.piece[i] for i in ids).decode("utf-8", errors="replace")

    def pieces(self, text: str) -> list[str]:
        return [self.piece[t].decode("utf-8", errors="replace") for t in self.encode(text)]


@functools.lru_cache(maxsize=4)
def shop_tokenizer(vocab_size: int = 800) -> Tokenizer:
    from .corpus import text
    return Tokenizer(train(text(), vocab_size))
