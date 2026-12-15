"""Byte-level BPE, the tokenizer family GPT models use.

Start from the 256 byte values, then repeatedly merge the most frequent
adjacent pair into a new token. Frequent words end up as one token; rare
words and typos fall back to pieces, and no text is ever unknown."""

from __future__ import annotations
import collections
import json
import pathlib
import re

# --8<-- [start:bpe]
SPLIT = re.compile(r" ?[A-Za-z]+| ?\d| ?[^\sA-Za-z\d]+|\s+")  # (1) never merge across words


def train_bpe(text: str, vocab_size: int = 512) -> list[tuple[int, int]]:
    words = collections.Counter(SPLIT.findall(text))
    seqs = {w: list(w.encode()) for w in words}
    merges = []
    for new_id in range(256, vocab_size):
        pairs = collections.Counter()
        for w, seq in seqs.items():
            for a, b in zip(seq, seq[1:]):
                pairs[a, b] += words[w]  # (2) count each pair by word frequency
        if not pairs:
            break
        best = max(pairs, key=pairs.get)
        merges.append(best)
        seqs = {w: _merge(seq, best, new_id) for w, seq in seqs.items()}
    return merges


def _merge(seq: list[int], pair: tuple[int, int], new_id: int) -> list[int]:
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
        self.merges = [tuple(m) for m in merges]
        self.rank = {m: 256 + i for i, m in enumerate(self.merges)}
        self.bytes = {i: bytes([i]) for i in range(256)}
        for (a, b), i in self.rank.items():
            self.bytes[i] = self.bytes[a] + self.bytes[b]
        self._cache: dict[str, list[int]] = {}

    @property
    def vocab_size(self) -> int:
        return 256 + len(self.merges)

    def _word(self, w: str) -> list[int]:
        if w not in self._cache:
            seq = list(w.encode())
            while len(seq) > 1:
                pair = min(zip(seq, seq[1:]), key=lambda p: self.rank.get(p, 1 << 30))
                if pair not in self.rank:
                    break
                seq = _merge(seq, pair, self.rank[pair])
            self._cache[w] = seq
        return self._cache[w]

    def encode(self, text: str) -> list[int]:
        return [t for w in SPLIT.findall(text) for t in self._word(w)]

    def decode(self, ids) -> str:
        return b"".join(self.bytes[int(i)] for i in ids).decode("utf-8", errors="replace")

    def pieces(self, text: str) -> list[str]:
        return [self.bytes[t].decode("utf-8", errors="replace") for t in self.encode(text)]

    def save(self, path: pathlib.Path):
        path.write_text(json.dumps(self.merges))

    @classmethod
    def load(cls, path: pathlib.Path) -> "Tokenizer":
        return cls(json.loads(path.read_text()))
