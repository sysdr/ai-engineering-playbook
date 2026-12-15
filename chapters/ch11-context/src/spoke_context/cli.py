"""spoke-context: build Spoke's context three ways under a token budget and check what survived."""

from __future__ import annotations

import argparse

from .budget import audit, budgeted
from .material import chats, tokens


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-context")
    p.add_argument("--budget", type=int, default=1200)
    p.add_argument("--show", type=int, help="print the budgeted context for chat N")
    a = p.parse_args(argv)
    cs = chats()
    if a.show is not None:
        print(budgeted(cs[a.show], a.budget))
        return
    full = sum(tokens("\n".join(t for _, t in c["turns"])) for c in cs) / len(cs)
    print(f"{len(cs)} chats, average history {full:.0f} tokens; budget {a.budget} tokens")
    print(f"{'strategy':18s} {'order # kept':>12s} {'policy kept':>12s} {'rules kept':>11s} "
          f"{'fits':>5s} {'avg tokens':>11s}")
    for name, r in audit(cs, a.budget).items():
        print(f"{name:18s} {r['order']:12.0%} {r['policy']:12.0%} {r['rules']:11.0%} "
              f"{r['fits']:5.0%} {r['tokens']:11.0f}")


if __name__ == "__main__":
    main()
