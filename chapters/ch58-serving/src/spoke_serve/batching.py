"""Static vs continuous batching, simulated step by step.

A decode step costs a fixed overhead plus a little per sequence in the
batch, so bigger batches are cheaper per token. Static batching waits for
the slowest request in a batch; continuous batching refills a free slot the
moment a request finishes."""

from __future__ import annotations
import random
from dataclasses import dataclass


@dataclass
class Req:
    arrive: float
    tokens: int
    start: float = -1.0
    done: float = -1.0
    left: int = 0


def workload(n: int = 400, rate: float = 20.0, seed: int = 58) -> list[Req]:
    """Requests per second `rate`; reply lengths mostly short, some long."""
    rng, t, out = random.Random(seed), 0.0, []
    for _ in range(n):
        t += rng.expovariate(rate)
        out.append(Req(t, rng.choice([20, 30, 40, 60, 200])))
    return out


def step_cost(batch: int, fixed_ms: float = 20.0, per_seq_ms: float = 0.6) -> float:
    return (fixed_ms + per_seq_ms * batch) / 1e3


# --8<-- [start:batching]
def simulate(reqs: list[Req], slots: int = 16, continuous: bool = True) -> list[Req]:
    reqs = [Req(r.arrive, r.tokens) for r in reqs]
    queue, running, t, i = [], [], 0.0, 0
    while i < len(reqs) or queue or running:
        while i < len(reqs) and reqs[i].arrive <= t:
            queue.append(reqs[i]); i += 1
        if continuous or not running:  # (1) static: only refill when the whole batch is done
            while queue and len(running) < slots:
                r = queue.pop(0); r.start, r.left = t, r.tokens; running.append(r)
        if not running:
            t = reqs[i].arrive if i < len(reqs) else t
            continue
        t += step_cost(len(running))  # (2) one token for every running request
        for r in running:
            r.left -= 1
            if r.left == 0:
                r.done = t
        running = [r for r in running if r.left > 0]  # (3) continuous: a slot frees right away
    return reqs
# --8<-- [end:batching]


def report(reqs: list[Req]) -> dict:
    lat = sorted(r.done - r.arrive for r in reqs)
    span = max(r.done for r in reqs) - min(r.arrive for r in reqs)
    return {"tok_s": sum(r.tokens for r in reqs) / span, "p50": lat[len(lat) // 2],
            "p95": lat[int(len(lat) * 0.95)], "wait_p95": sorted(r.start - r.arrive for r in reqs)[int(len(lat) * 0.95)]}
