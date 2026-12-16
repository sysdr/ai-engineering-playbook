"""spoke-platform: scaffold a feature, lint it, and score the company's fleet of AI features."""

from __future__ import annotations

import argparse
import pathlib
import sys

from . import fleet, scaffold
from .lint import lint


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-platform")
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("name")
    n.add_argument("--owner", required=True)
    n.add_argument("--root", default="features")
    li = sub.add_parser("lint")
    li.add_argument("path")
    sub.add_parser("fleet")
    a = p.parse_args(argv)
    if a.cmd == "new":
        d = scaffold.new(pathlib.Path(a.root), a.name, a.owner)
        print(f"created {d}: feature.toml, prompt.txt, evals/cases.jsonl")
        for rule, msg in lint(scaffold.load(d)):
            print(f"  to do  {msg}")
    elif a.cmd == "lint":
        findings = lint(scaffold.load(pathlib.Path(a.path)))
        for rule, msg in findings:
            print(f"  {rule:9s} {msg}")
        sys.exit(1 if findings else 0)
    else:
        s = fleet.scorecard()
        print(f"{s['compliant']} of {s['total']} AI features on the golden path")
        for name, f in s["rows"].items():
            print(f"  {name:16s} {'ok' if not f else '; '.join(m for _, m in f)}")
        print("most common gaps: " + ", ".join(f"{k} ({v})" for k, v in s["gaps"].items()))
        print(f"estimated hours to fix after launch: {s['hours']}")


if __name__ == "__main__":
    main()
