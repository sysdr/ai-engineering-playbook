"""Chunks to search, and training pairs made from the docs themselves.

No labeled questions are used for training: the 50 real questions from
Chapter 16 stay a clean test set. Training queries are the docs' own titles,
headings and sentences, roughed up to look like what customers type."""

from __future__ import annotations
import random
import re
from spoke_embed.corpus import load_corpus


def chunks(tok, size: int = 60) -> list[tuple[str, str]]:
    """(doc id, "Title: text") pieces of at most `size` tokens, title included."""
    out = []
    for d in load_corpus():
        if d.audience != "public":
            continue
        words = re.sub(r"[#*>|]", " ", d.text).split()
        piece: list[str] = []
        for w in words:
            if piece and len(tok.encode(f"{d.title}: {' '.join(piece + [w])}")) > size:
                out.append((d.id, f"{d.title}: {' '.join(piece)}"))
                piece = []
            piece.append(w)
        if piece:
            out.append((d.id, f"{d.title}: {' '.join(piece)}"))
    return out


def _rough(s: str, rng: random.Random) -> str:
    s = s.lower() if rng.random() < 0.7 else s
    return re.sub(r"[.?!,]", "", s) if rng.random() < 0.5 else s


def pairs(seed: int = 54) -> list[tuple[str, str]]:
    """(query-like text, doc id) from titles, headings and sentences."""
    rng = random.Random(seed)
    out = []
    for d in load_corpus():
        if d.audience != "public":
            continue
        lines = [d.title] + re.findall(r"^#+ (.+)$", d.text, re.M)
        lines += [s for s in re.split(r"(?<=[.?!])\s+", re.sub(r"[#*>|]", " ", d.text)) if 4 < len(s.split()) < 20]
        out += [(_rough(s.strip(), rng), d.id) for s in lines]
    return out
