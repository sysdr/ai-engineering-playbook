"""`spoke-reliability day|outage`: the Chapter 44 lab, offline."""

from __future__ import annotations
import argparse
from .client import day

STRATEGIES = ["naive", "retries", "fallback", "full"]
LABELS = {"naive": "one call, 60 s timeout", "retries": "+ retries with jitter, 12 s deadline",
          "fallback": "+ backup provider", "full": "+ circuit breaker, degraded reply"}  # fmt: skip


def pct(xs, p):
    xs = sorted(xs)
    return xs[int(p * (len(xs) - 1))]


def table(window=None):
    head = "the 14:00 outage (25 minutes)" if window else "a whole day (28,800 requests)"
    print(head)
    print(f"{'strategy':38} {'answered':>8} {'errors shown':>12} {'p95 s':>6} {'calls/req':>9}")
    for s in STRATEGIES:
        out = day(s)
        if window:
            out = out[window[0] * 20 // 60: window[1] * 20 // 60]
        ok = sum(o.ok for o in out) / len(out)
        shown = sum(not o.ok and not o.degraded for o in out)
        calls = sum(o.attempts for o in out) / len(out)
        print(f"{LABELS[s]:38} {ok:>8.2%} {shown:>12,} {pct([o.seconds for o in out], .95):>6.1f} {calls:>9.2f}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-reliability")
    ap.add_argument("cmd", choices=["day", "outage", "runbook"])
    a = ap.parse_args(argv)
    if a.cmd == "runbook":
        from .runbook import RUNBOOK
        return print(RUNBOOK)
    table((14 * 3600, 14 * 3600 + 25 * 60) if a.cmd == "outage" else None)
