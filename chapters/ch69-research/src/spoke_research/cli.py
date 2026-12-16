"""spoke-research: check five research briefs, then rank them as bets."""

from __future__ import annotations

import argparse

from .bet import rank
from .brief import BRIEFS, check


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-research")
    p.add_argument("what", choices=["briefs", "bets"], nargs="?", default="bets")
    a = p.parse_args(argv)
    if a.what == "briefs":
        for b in BRIEFS:
            issues = check(b)
            print(f"{b.idea}: {'ready' if not issues else f'{len(issues)} issue' + 's' * (len(issues) > 1)}")
            for x in issues:
                print(f"  - {x}")
        return
    print(f"  {'idea':22s} {'build now':>10s} {'spike first':>12s}  call")
    for r in rank():
        print(f"  {r['idea']:22s} {r['straight']:>10,.0f} {r['staged']:>12,.0f}  {r['call']}")


if __name__ == "__main__":
    main()
