"""`spoke-incidents list|suite|binding|impact`: the Chapter 51 lab, offline."""

from __future__ import annotations
import argparse
from .incidents import INCIDENTS
from .postmortem import impact
from .regression import OLD, binding_success, suite


def show():
    for i in INCIDENTS:
        print(f"{i['name']} ({i['when']}) -> {i['key']}\n  {i['what']}\n  control: {i['control']}")


def run_suite():
    print(f"{'incident':20} {'case':52} {'old':>5} {'fix':>5}  keep?")
    for (key, q, _), keep, before, after in suite():
        print(f"{key:20} {q[:52]:52} {before:>5.0%} {after:>5.0%}  "
              f"{'yes' if keep else 'no: cannot fail on ' + OLD.get(key, 'v5')}")  # fmt: skip


def binding():
    print(f"Ch. 47 controls, allow unknown actions: success {binding_success(False):.0%}")
    print(f"deny by default:                       success {binding_success(True):.0%}")


def show_impact():
    for k, v in impact().items():
        print(f"{k:20} {v:.1%}" if isinstance(v, float) else f"{k:20} {v}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-incidents")
    ap.add_argument("cmd", choices=["list", "suite", "binding", "impact"])
    a = ap.parse_args(argv)
    {"list": show, "suite": run_suite, "binding": binding, "impact": show_impact}[a.cmd]()
