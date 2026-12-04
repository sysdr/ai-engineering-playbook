"""`spoke-ab plan|peeking|run|srm`: the Chapter 46 lab, offline."""

from __future__ import annotations
import argparse
from .experiment import analyze, simulate
from .stats import peeking_false_positives, sample_size


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-ab")
    ap.add_argument("cmd", choices=["plan", "peeking", "run", "srm"])
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        for mde in (0.02, 0.03, 0.05):
            n = sample_size(0.62, mde)
            print(f"detect +{mde:.0%} on a 62% resolution rate: {n:,} conversations per arm "
                  f"({2 * n / 1200:.0f} days at 1,200 a day)")
    elif a.cmd == "peeking":
        daily, fixed, seq = peeking_false_positives()
        print("2,000 A/A tests (no real difference), 14 days each:")
        print(f"  check every day, stop at p < 0.05 : {daily:.1%} declare a winner")
        print(f"  check once, on day 14             : {fixed:.1%}")
        print(f"  5 planned looks, O'Brien-Fleming   : {seq:.1%}")
    else:
        for name, value, note in analyze(simulate(broken_logging=a.cmd == "srm")):
            note = f"{note:.1f}" + ("  STOP: broken split" if note > 10.8 else "  ok") if isinstance(note, float) else note
            print(f"{name:28} {value:>22}   {note}")
