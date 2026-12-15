"""`spoke-guards pii|injection|output`: the Chapter 48 lab, offline."""

from __future__ import annotations
import argparse
from .injection import outcomes, sweep
from .output import evaluate
from .pii import scoreboard


def pii():
    levels = ["naive", "luhn", "brand", "brand, no Luhn"]
    print(f"{'redacted as a card':22}" + "".join(f"{lv:>16}" for lv in levels))
    boards = [scoreboard(lv) for lv in levels]
    for kind in boards[0]:
        n = boards[0][kind][1]
        print(f"{kind:22}" + "".join(f"{b[kind][0]:>10}/{n:<5}" for b in boards))


def injection():
    _, rows = sweep()
    print("classifier threshold   attacks caught   paraphrased   legit flagged   legit that sounds risky")
    for t, caught, para, legit, scary in rows:
        print(f"{t:>20.1f} {caught:>16.0%} {para:>13.0%} {legit:>15.1%} {scary:>25.0%}")
    print("\nrules first, then classifier (restrict at 0.5, block at 0.9):")
    for kind, o in outcomes().items():
        n = sum(o.values())
        print(f"  {kind:24} " + "  ".join(f"{a} {c / n:>4.0%}" for a, c in o.items()))


def output():
    for mode, (tp, pos, fp, neg) in evaluate().items():
        print(f"{mode:16} caught {tp}/{pos}   false alarms {fp}/{neg}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-guards")
    ap.add_argument("cmd", choices=["pii", "injection", "output"])
    a = ap.parse_args(argv)
    {"pii": pii, "injection": injection, "output": output}[a.cmd]()
