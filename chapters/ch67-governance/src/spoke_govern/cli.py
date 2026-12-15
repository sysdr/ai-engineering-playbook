"""spoke-govern: classify the retailer's AI systems and check the risk register."""

from __future__ import annotations

import argparse
from collections import Counter

from .classify import DATES, classify, duties
from .register import REGISTER, gaps
from .systems import SYSTEMS


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-govern")
    p.add_argument("what", choices=["classify", "register", "duties"], nargs="?",
                   default="classify")
    p.add_argument("system", nargs="?")
    a = p.parse_args(argv)
    if a.what == "classify":
        tiers = {n: classify(s) for n, s in SYSTEMS.items()}
        for n, (tier, why) in tiers.items():
            print(f"  {n:17s} {tier:12s} {why}")
        c = Counter(t for t, _ in tiers.values())
        print(", ".join(f"{k} {c[k]}" for k in DATES) + f" (of {len(SYSTEMS)})")
    elif a.what == "duties":
        s = SYSTEMS[a.system]
        tier, why = classify(s)
        print(f"{a.system}: {tier} as {s['role']}, from {DATES[tier]} ({why})")
        for d in duties(s):
            print(f"  - {d}")
    else:
        top = sorted(REGISTER, key=lambda r: -r.score)[:5]
        print("top risks:")
        for r in top:
            print(f"  {r.score:2d}  {r.system:16s} {r.risk}")
        g = gaps(REGISTER, SYSTEMS)
        print(f"{len(g)} gaps:")
        for x in g:
            print(f"  {x}")


if __name__ == "__main__":
    main()
