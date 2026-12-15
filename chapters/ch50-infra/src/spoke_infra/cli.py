"""`spoke-infra size|breakeven|report|serve`: the Chapter 50 lab."""

from __future__ import annotations
import argparse
from .capacity import monthly_cost, replicas, tokens_per_minute


def size():
    print(f"{'peak conversations/hour':>24} {'in flight':>9} {'replicas':>8} {'tokens/minute':>14}")
    for peak in (480, 4_800, 48_000):
        n, inflight = replicas(peak)
        print(f"{peak:>24,} {inflight:>9.1f} {n:>8} {tokens_per_minute(peak):>14,.0f}")


def breakeven():
    print(f"{'conversations/month':>20} {'API':>9} {'H100s':>5} {'dedicated':>9} {'serverless':>11} {'cold starts':>12}")
    for v in (30_000, 300_000, 1_000_000, 3_000_000, 10_000_000):
        c = monthly_cost(v)
        print(f"{v:>20,} {c['API']:>9,.0f} {c['GPUs']:>5} {c['dedicated H100']:>9,.0f} "
              f"{c['serverless H100']:>11,.0f} {c['cold starts']:>12,}")  # fmt: skip


def report():
    from .report import checks

    rows = checks()
    for chapter, what, ok in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {chapter:18} {what}")
    print(f"\n{sum(ok for *_, ok in rows)}/{len(rows)} guarantees hold")
    return 0 if all(ok for *_, ok in rows) else 1


def serve():
    import uvicorn

    uvicorn.run("spoke_infra.app:app", port=8000)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-infra")
    ap.add_argument("cmd", choices=["size", "breakeven", "report", "serve"])
    a = ap.parse_args(argv)
    return {"size": size, "breakeven": breakeven, "report": report, "serve": serve}[a.cmd]()
