"""spoke-ux: compare approval designs, then review the intake screens."""

from __future__ import annotations

import argparse

from .actions import DESIGNS, day
from .patterns import SCREENS, review


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-ux")
    p.add_argument("what", choices=["designs", "review"], nargs="?", default="designs")
    a = p.parse_args(argv)
    if a.what == "designs":
        print(f"  {'design':12s} {'approvals':>9s} {'attention':>9s} {'wrong out':>9s} "
              f"{'cost/day':>9s} {'staff min':>9s}")
        for d in DESIGNS:
            r = day(d)
            print(f"  {d:12s} {r['approvals']:>9d} {r['attention']:>9.0%} {r['leaked']:>9.1f} "
                  f"{r['cost']:>9.2f} {r['staff_min']:>9.1f}")
    else:
        for name, s in SCREENS.items():
            f = review(s)
            print(f"{name}: {'passes' if not f else f'{len(f)} findings'}")
            for x in f:
                print(f"  - {x}")


if __name__ == "__main__":
    main()
