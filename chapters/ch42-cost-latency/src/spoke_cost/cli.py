"""`spoke-cost levers`: the Chapter 42 lab, offline."""

from __future__ import annotations
import argparse
from .simulate import LEVERS, diff_ci, week


def levers():
    base = week(LEVERS[0][1])
    print(f"{'change (cumulative)':31} {'$/1k':>6} {'first':>7} {'p50':>7} {'p95':>7} "
          f"{'pass':>4}  vs baseline")
    for name, shape in LEVERS:
        r = week(shape)
        lo, hi = diff_ci(base["passed"], r["passed"])
        same = "-" if r is base or shape == LEVERS[0][1] else (
            f"{'equal' if lo <= 0 <= hi or lo > 0 else 'WORSE'} {lo:+.1%}..{hi:+.1%}")
        print(f"{name:31} {r['usd_per_1k']:>6.2f} {r['first_p50']:>5,.0f}ms {r['p50']:>5,.0f}ms "
              f"{r['p95']:>5,.0f}ms {r['pass']:>4.0%}  {same}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-cost")
    ap.add_argument("cmd", choices=["levers"])
    ap.parse_args(argv)
    levers()
