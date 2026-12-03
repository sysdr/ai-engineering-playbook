"""`spoke-voice bench`: 20 simulated turns, p50 and p95 per stage against a budget."""

from __future__ import annotations
import argparse
import asyncio
import random
import statistics
from .turn import Sim, VoiceBot, latency_ms

QUESTIONS = [
    "Where is my order",
    "Do you rent e-bikes",
    "Is Boise open Monday",
    "How much is a tune-up",
    "Can I return a helmet",
    "What size bike for 5 foot 10",
]


async def bench(
    n: int = 20,
    budget_ms: float = 800,
    jitter: float = 0.3,
    seed: int = 0,
    **sim,
) -> dict:
    rng = random.Random(seed)
    sims = []
    for _ in range(n):
        s = Sim(**sim)
        s.llm_ttft *= 1 + rng.uniform(-jitter, jitter)  # providers vary
        s.tts_first_audio *= 1 + rng.uniform(-jitter, jitter)
        sims.append(s)
    turns = await asyncio.gather(
        *(
            VoiceBot(s).start(QUESTIONS[i % len(QUESTIONS)])
            for i, s in enumerate(sims)
        )
    )
    rows = [latency_ms(t) for t in turns]  # simulated turns can run side by side

    def pct(k, p):
        return statistics.quantiles([r[k] for r in rows], n=20)[int(p / 5) - 1]

    return {
        k: (statistics.median(r[k] for r in rows), pct(k, 95)) for k in rows[0]
    } | {"budget": budget_ms}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-voice")
    ap.add_argument("cmd", choices=["bench"])
    ap.add_argument("--budget", type=float, default=800)
    ap.add_argument("--silence", type=float, default=0.30, help="endpointing, s")
    ap.add_argument("--ttft", type=float, default=0.35, help="model TTFT, s")
    a = ap.parse_args(argv)
    sim = {"endpoint_silence": a.silence, "llm_ttft": a.ttft}
    r = asyncio.run(bench(budget_ms=a.budget, **sim))
    print(f"{'stage':<7}{'p50 ms':>8}{'p95 ms':>8}")
    for k in ("stt", "llm", "tts", "total"):
        print(f"{k:<7}{r[k][0]:>8.0f}{r[k][1]:>8.0f}")
    print(
        "PASS" if r["total"][0] <= a.budget else "OVER BUDGET",
        f"(p50 end-of-speech to first audio <= {a.budget:.0f} ms)",
    )
