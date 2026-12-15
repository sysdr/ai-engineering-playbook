"""Run 300 support requests through three client setups and compare the outcomes."""

from __future__ import annotations

import random

from playbook import llm

from .client import Cache, Client, Ledger
from .flaky import FlakyProvider, VirtualClock

SYSTEM = "You are Spoke, the support assistant for Spoke & Chain."
QUESTIONS = [f"common question {i}" for i in range(40)] + [f"rare question {i}" for i in range(200)]


def traffic(n: int = 300, seed: int = 3) -> list[str]:
    rng = random.Random(seed)                     # 60% of traffic is the same 40 questions
    return [rng.choice(QUESTIONS[:40]) if rng.random() < 0.6 else rng.choice(QUESTIONS[40:])
            for _ in range(n)]


def run(setup: str, n: int = 300, outage: bool = False) -> dict:
    clock = VirtualClock()
    provider = FlakyProvider(clock, outage_model="smart" if outage else None)
    kw = {"bare": dict(retries=0, fallback=None, trip_after=10**9),
          "retries": dict(retries=3, fallback="fast", trip_after=10**9),
          "+breaker": dict(retries=3, fallback="fast"),
          "+cache": dict(retries=3, fallback="fast", cache=Cache())}[setup]
    client = Client(clock=clock, sleep=clock.sleep, ledger=Ledger(), **kw)
    ok, secs = 0, []
    with llm.use(provider):
        for q in traffic(n):
            t0 = clock()
            try:
                client.complete(SYSTEM, q, feature="reply")
                ok += 1
            except Exception:
                pass
            secs.append(clock() - t0)
    rows = client.ledger.rows
    secs.sort()
    return {"setup": setup, "ok": ok / n, "cost": sum(r["cost"] for r in rows),
            "cached": sum(r["cached"] for r in rows) / n, "p50": secs[n // 2],
            "p95": secs[int(n * 0.95)], "fallback": sum(r["model"] == "fast" for r in rows),
            "provider_calls": provider.calls}
