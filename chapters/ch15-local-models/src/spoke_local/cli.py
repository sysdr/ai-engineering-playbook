"""spoke-local: memory math, local models on Chapter 9's cases, break-even, and the Part II report."""

from __future__ import annotations

import argparse
import sys

from . import compare, memory, report


def cmd_memory(a):
    print(f"memory for an {a.context:,}-token context, one user (GB)")
    print(f"{'model':6s} {'bits':>4s} {'weights':>8s} {'kv cache':>9s} {'total':>6s}  smallest that fits")
    for r in memory.table(a.context):
        fits = f"{r['fits']} GB" if r["fits"] else "more than 80 GB"
        print(f"{r['model']:6s} {r['bits']:4d} {r['weights']:8.1f} {r['kv']:9.2f} {r['total']:6.1f}  {fits}")


def cmd_compare(a):
    print("triage, Chapter 9's 10 cases; bar 90% (local models simulated)")
    for name, m in compare.triage_table().items():
        print(f"  {name:13s} accuracy {m['acc']:4.0%}  p95 {m['p95']:.2f}s  $ per 10k {m['cost_10k']:.2f}")
    n = compare.breakeven(a.hardware, 0.10, 0.50, 500, 20)
    print(f"\nbreak-even vs Haiku 5.5 at 500 in / 20 out tokens per task, ${a.hardware:.0f}/month of "
          f"hardware: {n:,.0f} tasks a month")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-local")
    sub = p.add_subparsers(required=True)
    m = sub.add_parser("memory")
    m.add_argument("--context", type=int, default=8192)
    m.set_defaults(fn=cmd_memory)
    c = sub.add_parser("compare")
    c.add_argument("--hardware", type=float, default=150.0, help="USD per month, all-in")
    c.set_defaults(fn=cmd_compare)
    sub.add_parser("report").set_defaults(fn=lambda a: sys.exit(0 if report.report() else 1))
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
