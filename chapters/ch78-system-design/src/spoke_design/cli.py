"""spoke-design: list worked designs, size the support agent and grade an answer."""

from __future__ import annotations

import argparse
import pathlib

from .designs import DESIGNS
from .rubric import score, total
from .sizing import Load, size

ANSWERS = pathlib.Path(__file__).resolve().parents[2] / "answers"


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-design")
    p.add_argument("cmd", choices=["list", "size", "grade"], nargs="?", default="size")
    p.add_argument("answer", nargs="*", default=["weak", "strong"])
    a = p.parse_args(argv)
    if a.cmd == "list":
        for d in DESIGNS:
            print(f"  {d.name:27s} {d.numbers}")
    elif a.cmd == "size":
        s = size(Load())
        print("support agent for 1M users")
        print(f"  conversations a month   {s['conversations']:>12,.0f}")
        print(f"  turns a month           {s['turns']:>12,.0f}")
        print(f"  peak turns a second     {s['peak_rps']:>12.1f}")
        print(f"  peak tokens a second    {s['tokens_per_s_peak']:>12,.0f}")
        money = lambda v, f=",.0f": f"${v:{f}}"
        print(f"  model cost a month      {money(s['cost_month']):>12}")
        print(f"  all large, no cache     {money(s['naive_cost_month']):>12}")
        print(f"  cost per conversation   {money(s['cost_per_conv'], '.4f'):>12}")
    else:
        for name in a.answer:
            path = pathlib.Path(name)
            text = (path if path.exists() else ANSWERS / f"{name}.md").read_text()
            sc = score(text)
            got, out_of = total(sc)
            print(f"{name}: {got}/{out_of}")
            items = [f"{k} {v}" for k, v in sc.items()]
            print("  " + "  ".join(items[:5]))
            print("  " + "  ".join(items[5:]))


if __name__ == "__main__":
    main()
