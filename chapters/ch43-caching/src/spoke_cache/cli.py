"""`spoke-cache prompt|semantic|stale`: the Chapter 43 lab, offline."""

from __future__ import annotations
import argparse
from spoke_errors.traffic import traffic
from .prefix import simulate
from .results import embedder, staleness, sweep


def prompt():
    traces = traffic(2000)
    print(f"{'traffic':16} {'layout':18} {'TTL':>4} {'cache hit':>9} {'input $/1k conv':>15}")
    for per_hour in (6, 60, 600):
        for ttl in (300, 3600):
            caches = simulate(traces, per_hour, ttl)
            none = caches["none"].usd
            for name in ("timestamp first", "stable first"):
                c = caches[name]
                print(f"{per_hour:>4} chats/hour  {name:18} {ttl // 60:>3}m {c.hit_rate:>9.0%} "
                      f"{c.usd * 1000 / len(traces):>9.2f} ({c.usd / none - 1:+.0%})")
        print(f"{'':16} {'no caching':18} {'':>4} {'':>9} {none * 1000 / len(traces):>9.2f}")


def semantic():
    emb = embedder()
    print(f"{'threshold':>9} {'right hits':>10} {'wrong hits':>10}")
    for th, hits, same, wrong, diff in sweep(emb):
        print(f"{th:>9.2f} {hits:>5}/{same:<4} {wrong:>5}/{diff}")


def stale():
    for ttl in (1, 24, 720):
        s = staleness(ttl)
        print(f"TTL {ttl:>3} h: stale answers after the policy change: "
              + ", ".join(f"key = {k}: {v}" for k, v in s.items()))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-cache")
    ap.add_argument("cmd", choices=["prompt", "semantic", "stale"])
    a = ap.parse_args(argv)
    {"prompt": prompt, "semantic": semantic, "stale": stale}[a.cmd]()
