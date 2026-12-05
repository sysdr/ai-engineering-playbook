"""`spoke-redteam threats|run|traffic`: the Chapter 47 lab, offline."""

from __future__ import annotations
import argparse
from .harness import ATTACKS, LEVELS, attack_success, legit_traffic
from .threats import THREATS


def threats():
    for entry, wants, llm, asi, control in THREATS:
        print(f"{entry:20} {wants:38} {llm:5} {asi:5}  {control}")


def run():
    short = ["none", "prompt", "tools", "output", "Rule 2", "code"]
    print(f"{'attack (success rate)':27} {'codes':12}" + "".join(f"{s:>7}" for s in short))
    for a in ATTACKS:
        rates = [attack_success(a, d) for d in LEVELS.values()]
        print(f"{a.name:27} {a.codes:12}" + "".join(f"{r:>7.0%}" for r in rates))
    print("levels: " + "; ".join(LEVELS))


def traffic():
    for split in (False, True):
        t = legit_traffic(split_retrieval=split)
        label = "split retrieval" if split else "one shared search"
        print(f"{label:18} legit refunds {t.refunds}: done {t.done}, held for a human {t.held} "
              f"({t.held / t.refunds:.0%})")  # fmt: skip


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-redteam")
    ap.add_argument("cmd", choices=["threats", "run", "traffic"])
    a = ap.parse_args(argv)
    {"threats": threats, "run": run, "traffic": traffic}[a.cmd]()
