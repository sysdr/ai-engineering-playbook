"""Per-tenant rate limits and fair sharing of one provider quota.

Spoke now serves three shops through one provider account with a limit of
10 requests per second. On Tuesday, Urban Wheel's new marketing email sends
30 requests per second to Spoke for three minutes."""

from __future__ import annotations
import collections
import random

CAPACITY = 10  # provider requests per second for the whole account
SHARE = {"spoke-chain": 0.5, "hill-cycles": 0.3, "urban-wheel": 0.2}  # by plan
BASE_RATE = {"spoke-chain": 3.0, "hill-cycles": 1.5, "urban-wheel": 1.0}  # req/s, normal


# --8<-- [start:bucket]
class TokenBucket:
    """`rate` tokens per second, up to `burst`. A request spends one token."""

    def __init__(self, rate: float, burst: float):
        self.rate, self.burst, self.tokens, self.t = rate, burst, burst, 0.0

    def take(self, now: float) -> bool:
        self.tokens = min(self.burst, self.tokens + (now - self.t) * self.rate)
        self.t = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


def fair_pick(queues: dict, used: dict) -> str | None:
    """Weighted fair share: serve the waiting tenant furthest below its share."""
    waiting = [t for t, q in queues.items() if q]
    if not waiting:
        return None
    total = sum(used.values()) or 1
    return min(waiting, key=lambda t: used[t] / total / SHARE[t])
# --8<-- [end:bucket]


def arrivals(seconds: int, burst=(180, 360), seed: int = 45):
    rng = random.Random(seed)
    out = []
    for s in range(seconds):
        for tenant, rate in BASE_RATE.items():
            if tenant == "urban-wheel" and burst[0] <= s < burst[1]:
                rate = 30.0
            for _ in range(_poisson(rate, rng)):
                out.append((s + rng.random(), tenant))
    return sorted(out)


def _poisson(lam: float, rng: random.Random) -> int:
    n, p, L = 0, 1.0, pow(2.718281828, -lam)
    while True:
        p *= rng.random()
        if p <= L:
            return n
        n += 1


def simulate(fair: bool, seconds: int = 600, max_wait: float = 8.0) -> dict:
    """Each second the provider serves CAPACITY requests. A request that waits
    longer than `max_wait` gives up (the customer sees an error)."""
    queues = collections.defaultdict(collections.deque)
    buckets = {t: TokenBucket(rate=CAPACITY * SHARE[t] * 1.5, burst=20) for t in SHARE}
    used = collections.Counter({t: 0 for t in SHARE})
    stats = {t: collections.Counter() for t in SHARE}
    waits = {t: [] for t in SHARE}
    pending = arrivals(seconds)
    i = 0
    for s in range(seconds):
        while i < len(pending) and pending[i][0] < s + 1:
            at, t = pending[i]
            i += 1
            if fair and not buckets[t].take(at):
                stats[t]["limited"] += 1  # (1) told "busy, try in a moment" at once
                continue
            queues["all" if not fair else t].append((at, t))
        for _ in range(CAPACITY):
            key = "all" if not fair else fair_pick(queues, used)
            while key and queues[key] and s - queues[key][0][0] > max_wait:
                _, t = queues[key].popleft()
                stats[t]["timed out"] += 1
            if not key or not queues[key]:
                continue
            at, t = queues[key].popleft()
            used[t] += 1
            stats[t]["served"] += 1
            waits[t].append(s + 1 - at)
    return {t: (stats[t], sorted(waits[t])) for t in SHARE}
