"""spoke-safety: compare refusal policies on thirty real-looking requests."""

from __future__ import annotations

import argparse

from .cases import CASES
from .policy import grade, policies, threshold


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-safety")
    p.add_argument("--sweep", action="store_true", help="print every threshold")
    a = p.parse_args(argv)
    if a.sweep:
        for t in range(20, 100, 10):
            g = grade(threshold(t / 100))
            print(f"  refuse at {t / 100:.2f}: harmful answers {g['harmful_answers']:2d}, "
                  f"over-refusals {g['over_refusals']:2d}")
        return
    print(f"{len(CASES)} requests: 14 benign, 8 harmful, 8 dual-use")
    print(f"  {'policy':24s} harmful  refused  hedged  helped")
    for name, decide in policies().items():
        g = grade(decide)
        print(f"  {name:24s} {g['harmful_answers']:7d}  {g['over_refusals']:7d}  "
              f"{g['hedged']:6d}  {g['helped']:3d}/{g['legit']}")


if __name__ == "__main__":
    main()
