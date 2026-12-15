"""spoke-pricing: compare price plans, then watch the feedback loop work."""

from __future__ import annotations

import argparse

from .feedback import weeks
from .pricing import PLANS, SHOPS, judge


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-pricing")
    p.add_argument("what", choices=["plans", "feedback"], nargs="?", default="plans")
    a = p.parse_args(argv)
    if a.what == "plans":
        print(f"{len(SHOPS)} pilot shops, {min(SHOPS)} to {max(SHOPS):,} conversations a month")
        print(f"  {'plan':20s} {'revenue':>9s} {'margin':>7s} {'losing':>7s} {'overpaying':>11s}")
        for name, plan in PLANS.items():
            j = judge(plan)
            print(f"  {name:20s} {j['revenue']:>9,.0f} {j['margin']:>7.0%} {j['losing']:>7d} "
                  f"{j['overpaying']:>11d}")
    else:
        on, off = weeks(), weeks(loop=False)
        print("  week  " + " ".join(f"{w:>5d}" for w in range(1, len(on) + 1)))
        print("  loop  " + " ".join(f"{x:>5.1%}" for x in on))
        print("  none  " + " ".join(f"{x:>5.1%}" for x in off))


if __name__ == "__main__":
    main()
