"""spoke-econ: what Spoke earns and costs each month, and which guesses matter."""

from __future__ import annotations

import argparse

from .model import SCENARIOS, Inputs, monthly, tornado


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-econ")
    p.add_argument("what", choices=["month", "tornado", "models"], nargs="?", default="month")
    a = p.parse_args(argv)
    i = Inputs()
    if a.what == "month":
        m = monthly(i)
        for k in ("savings", "wrong", "model", "run", "team", "net"):
            print(f"  {k:8s} ${m[k]:>10,.0f}")
        print(f"  cost per conversation ${m['per_conv_cost']:.3f}, "
              f"model share {m['model'] / (m['run'] + m['team']):.0%}")
        print(f"  payback of ${i.build_cost:,.0f} build: {m['payback_months']:.1f} months")
    elif a.what == "tornado":
        print("change in monthly net when each guess moves by +/-30%:")
        for name, width in tornado(i):
            print(f"  {name:15s} ${width:>10,.0f}")
    else:
        base = monthly(SCENARIOS["today (middle model)"])["net"]
        for name, s in SCENARIOS.items():
            m = monthly(s)
            print(f"  {name:24s} model ${m['model']:>7,.0f}  net ${m['net']:>9,.0f}  "
                  f"vs today {m['net'] - base:>+9,.0f}")


if __name__ == "__main__":
    main()
