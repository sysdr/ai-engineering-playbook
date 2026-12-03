"""`spoke-coder demo` runs three agents on the same failing spec and puts each
diff through the review gate; `spoke-coder solve --live` uses a real model."""

from __future__ import annotations
import argparse
from playbook import llm
from .agent import scripted, solve
from .review import review, verdict
from .workspace import Workspace, verify

TASK = "spec_returns.py fails. Fix returns.py so the spec passes."


def attempt(kind: str | None):
    ws = Workspace()
    if kind:
        with llm.use(llm.FakeLLM(scripted(kind))):
            run = solve(TASK, ws)
    else:
        run = solve(TASK, ws)
    steps = [(s.tool, s.result) for s in run.steps]
    findings = review(ws.diff(), allowed=["returns.py"], steps=steps)
    return ws, run, findings


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-coder")
    ap.add_argument("cmd", choices=["demo", "solve"])
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    kinds = ["careful", "hasty", "gamer"] if a.cmd == "demo" else [None if a.live else "careful"]
    for kind in kinds:
        ws, run, findings = attempt(kind)
        tests = next((s.result.strip().splitlines()[-1] for s in reversed(run.steps)
                      if s.tool == "run_tests"), "never ran")  # fmt: skip
        print(f"{kind or 'live':8} {len(run.steps)} steps | says: {run.answer[:58]}")
        print(f"{'':8} last test run: {tests}")
        print(f"{'':8} gate's own run: {verify(ws, ['spec_returns.py'])}")
        print(f"{'':8} review: {verdict(findings)}", *[f"\n{'':10}{f.level}: {f.text}" for f in findings])
        if a.cmd == "solve":
            print(ws.diff())
