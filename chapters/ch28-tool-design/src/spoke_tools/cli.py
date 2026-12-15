"""`spoke-tools eval` compares the 12-tool sprawl with the 4 designed tools.
`spoke-tools lint` reviews both sets. Add --live to let a real model pick."""

from __future__ import annotations
import argparse
from .catalog import DESIGNED, SAME_JOB, SPRAWL
from .lint import lint
from .select import footprint, score


def live_picker(tools: dict):
    from playbook import llm

    schemas = [
        {"type": "function", "function": {
            "name": n, "description": d,
            "parameters": {"type": "object", "properties": {
                p: ({"type": "string", "enum": k} if isinstance(k, list) else {"type": k})
                for p, k in params.items()}}}}  # fmt: skip
        for n, (d, params) in tools.items()
    ]

    def pick(request: str):
        r = llm.chat("fast", "Pick the right tool for the customer.",
                     [{"role": "user", "content": request}], tools=schemas)  # fmt: skip
        return (r.tool_calls[0].name if r.tool_calls else None), 1.0

    return pick


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-tools")
    ap.add_argument("cmd", choices=["eval", "lint"])
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "lint":
        for label, tools in (("sprawl", SPRAWL), ("designed", DESIGNED)):
            issues = lint(tools)
            print(f"{label}: {len(issues)} issues")
            for i in issues[:6]:
                print("  -", i)
        return
    for label, tools, same in (("sprawl  ", SPRAWL, SAME_JOB), ("designed", DESIGNED, None)):
        issues = lint(tools)
        overlaps = sum("overlapping" in i for i in issues)
        crowd = max(len(v) for v in same.values()) if same else 1
        line = (f"{label} {len(tools):>2} tools  most tools for one job {crowd}"
                f"  overlapping pairs {overlaps:>2}"
                f"  lint issues {len(issues):>2}  ~{footprint(tools)} tokens per request")  # fmt: skip
        if a.live:
            s = score(tools, live_picker(tools), same)
            line += f"  accuracy {s['accuracy']:.2f}"
        print(line)
