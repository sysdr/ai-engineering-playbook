"""`spoke-cost levers`: the Chapter 42 lab, offline."""

from __future__ import annotations
import argparse
from .simulate import LEVERS, diff_ci, week


def levers():
    base = week(LEVERS[0][1])
    print(f"{'change (cumulative)':34} {'$/1k conv':>9} {'first words':>11} {'p50 total':>9} "
          f"{'p95 total':>9} {'pass':>5}  vs baseline")
    for name, shape in LEVERS:
        r = week(shape)
        lo, hi = diff_ci(base["passed"], r["passed"])
        same = "-" if r is base or shape == LEVERS[0][1] else (
            f"{'equal' if lo <= 0 <= hi or lo > 0 else 'WORSE'} ({lo:+.1%} to {hi:+.1%})")
        print(f"{name:34} {r['usd_per_1k']:>9.2f} {r['first_p50']:>9,.0f}ms {r['p50']:>7,.0f}ms "
              f"{r['p95']:>7,.0f}ms {r['pass']:>5.0%}  {same}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-cost")
    ap.add_argument("cmd", choices=["levers"])
    ap.parse_args(argv)
    levers()
