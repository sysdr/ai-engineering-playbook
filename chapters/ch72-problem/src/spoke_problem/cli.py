"""spoke-problem: the one-afternoon feasibility check."""

from __future__ import annotations

import argparse

from .check import candidates, run_intake, value


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-problem")
    p.add_argument("what", choices=["intake", "rank"], nargs="?", default="rank")
    p.add_argument("--live", action="store_true", help="use a real model through playbook.llm")
    a = p.parse_args(argv)
    if a.what == "intake":
        r = run_intake(a.live)
        for msg, want, got in r["rows"]:
            mark = "ok " if got == want or (want == "inspect" and got == "needs a look") else "-- "
            print(f"  {mark}{msg:56s} {got}")
        print(f"right {r['right']}, unsure {r['unsure']}, wrong {r['wrong']} of {len(r['rows'])}")
        return
    print(f"  {'problem':16s} {'right':>5s} {'net/shop/mo':>12s} {'worst case':>11s}  call")
    for c in candidates(a.live):
        v = value(c)
        print(f"  {c.name:16s} {c.right:>2d}/20 {v['net']:>12,.0f} {v['net_low']:>11,.0f}  {v['call']}")


if __name__ == "__main__":
    main()
