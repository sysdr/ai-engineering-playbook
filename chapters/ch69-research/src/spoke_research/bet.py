"""Expected value of an idea, built straight away or tested first with a cheap spike."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Idea:
    name: str
    p_good: float          # chance the idea works on our data, before any test
    value: float           # value over 12 months if it works, in dollars
    build: float           # cost to build and ship it properly
    spike: float           # cost of a time-boxed test against the kill criteria
    hit: float = 0.9       # chance the spike passes if the idea is good
    false_pass: float = 0.2  # chance the spike passes if the idea is bad


# --8<-- [start:ev]
def ev_straight(i: Idea) -> float:
    return i.p_good * i.value - i.build                          # (1)


def ev_staged(i: Idea) -> float:
    p_pass = i.p_good * i.hit + (1 - i.p_good) * i.false_pass
    p_good_if_pass = i.p_good * i.hit / p_pass                     # (2)
    after = max(0.0, p_good_if_pass * i.value - i.build)           # (3)
    return -i.spike + p_pass * after
# --8<-- [end:ev]


IDEAS = [
    Idea("contextual retrieval", 0.7, 90_000, 25_000, 6_000),
    Idea("long context, no RAG", 0.25, 60_000, 50_000, 5_000),
    Idea("distilled router", 0.5, 60_000, 20_000, 8_000),
    Idea("voice channel", 0.3, 300_000, 120_000, 15_000),
    Idea("speculative decoding", 0.7, 2_000, 30_000, 4_000),
]


def rank(ideas=IDEAS) -> list[dict]:
    rows = []
    for i in ideas:
        s, g = ev_straight(i), ev_staged(i)
        best = max(("build now", s), ("spike first", g), ("drop", 0.0), key=lambda x: x[1])
        rows.append({"idea": i.name, "straight": s, "staged": g, "call": best[0]})
    return sorted(rows, key=lambda r: -max(r["straight"], r["staged"]))
