"""spoke-choose: the same 30 cases on three models, with quality, cost and latency side by side."""

from __future__ import annotations

import argparse

from .compare import BARS, compare, wilson_low


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-choose")
    p.add_argument("--live", action="store_true", help="call real models through playbook.llm")
    a = p.parse_args(argv)
    summary, picks = compare(a.live)
    print("simulated models (run with --live for real ones)" if not a.live else "live models")
    print(f"{'task':8s} {'model':11s} {'accuracy':>8s} {'$ per 10k':>10s} {'p95 secs':>9s} {'could be as low as':>18s}")
    for task, by_model in summary.items():
        for name, m in by_model.items():
            print(f"{task:8s} {name:11s} {m['acc']:8.0%} {m['cost_10k']:10.2f} {m['p95']:9.2f} {wilson_low(round(m['acc'] * 10), 10):18.0%}")
    print()
    for task, pick in picks.items():
        acc, p95 = BARS[task]
        print(f"{task:8s} bar: accuracy >= {acc:.0%}, p95 <= {p95:g}s  ->  {pick or 'no model passes'}")


if __name__ == "__main__":
    main()
