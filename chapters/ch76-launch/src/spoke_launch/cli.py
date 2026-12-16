"""spoke-launch: the checklist, then the rollout dashboard week by week."""

from __future__ import annotations

import argparse

from .checklist import items
from .rollout import WEEKS, decide


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-launch")
    p.add_argument("what", choices=["checklist", "rollout"], nargs="?", default="rollout")
    a = p.parse_args(argv)
    if a.what == "checklist":
        rows = list(items())
        for name, ok in rows:
            print(f"  [{'x' if ok else ' '}] {name}")
        print(f"{sum(ok for _, ok in rows)} of {len(rows)} ready")
        return
    print("  week shops resolved edited complaints/1k  p95   decision")
    for w in WEEKS:
        d, why = decide(w)
        print(f"  {w['week']:>4d} {w['shops']:>5.0%} {w['resolved']:>8.0%} {w['edited']:>6.0%} "
              f"{w['complaints_per_1k']:>14.1f} {w['p95_s']:>4.1f}s  {d}"
              + (f" ({', '.join(why)})" if why else ""))
        if w.get("note"):
            print(f"       {w['note']}")


if __name__ == "__main__":
    main()
