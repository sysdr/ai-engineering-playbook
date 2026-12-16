"""spoke-client: the same 300 requests through a bare call, retries with fallback, and a cache."""

from __future__ import annotations

import argparse

from .demo import run


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-client")
    p.add_argument("--outage", action="store_true", help="the main model is down for the whole run")
    a = p.parse_args(argv)
    print("300 requests, simulated provider: 8% rate limits, 3% server errors, 2% timeouts"
          + (", main model down" if a.outage else ""))
    print(f"{'setup':14s} {'succeeded':>9s} {'cost $':>7s} {'cache hits':>10s} {'p50 s':>6s} "
          f"{'p95 s':>6s} {'fallbacks':>9s} {'provider calls':>14s}")
    for setup in ("bare", "retries", "+breaker", "+cache"):
        r = run(setup, outage=a.outage)
        print(f"{setup:14s} {r['ok']:9.1%} {r['cost']:7.3f} {r['cached']:10.0%} {r['p50']:6.2f} "
              f"{r['p95']:6.2f} {r['fallback']:9d} {r['provider_calls']:14d}")


if __name__ == "__main__":
    main()
