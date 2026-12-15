"""`spoke-ops show|ci|canary`: the Chapter 41 lab, offline."""

from __future__ import annotations
import argparse
import collections
import pathlib
import random
import sys
import tempfile
from spoke_gate.evals import gate, run
from spoke_gate.golden import load as golden
from spoke_gate.system import VERSIONS
from .canary import PER_STAGE, rollout, serve
from .registry import Labels, load

VERSIONS.setdefault("v7", dict(VERSIONS["v5"]))  # same behavior on the golden set


def ci(base: str, cand: str) -> int:
    cases = golden()
    reasons = gate(run(cases, base, trials=5), run(cases, cand, trials=5))
    print(f"offline gate {base} -> {cand}: {'PASS' if not reasons else 'FAIL'}")
    for r in reasons:
        print("  " + r)
    return 1 if reasons else 0  # (CI fails the build on a non-zero exit)


def canary():
    labels = Labels(pathlib.Path(tempfile.mkdtemp()) / "labels.json")
    log, result = rollout(labels)
    for pct, n, alarms in log:
        print(f"stage {pct:>3}%: {n:>4} canary requests of {PER_STAGE} -> "
              + ("; ".join(alarms) if alarms else "healthy"))
    print(f"result: {result}; labels now {labels.get()}")
    rng = random.Random(7)
    rates = collections.defaultdict(list)
    for tenant in ("spoke-chain", "hill-cycles", "urban-wheel"):
        for v in ("v5", "v7"):
            rates[tenant].append(sum(serve(v, tenant, rng).guessed for _ in range(4000)) / 4000)
    print("guessed-status rate by tenant (v5 -> v7):",
          ", ".join(f"{t} {a:.1%} -> {b:.1%}" for t, (a, b) in rates.items()))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-ops")
    ap.add_argument("cmd", choices=["show", "ci", "canary"])
    ap.add_argument("versions", nargs="*", default=["v5", "v7"])
    a = ap.parse_args(argv)
    if a.cmd == "show":
        for v in a.versions:
            p = load("support", v)
            print(f"support/{v}  digest {p['digest']}  model {p['model']}")
    elif a.cmd == "ci":
        sys.exit(ci(*a.versions))
    else:
        canary()
