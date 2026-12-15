"""`spoke-hitl demo` runs a day at the approvals desk; `spoke-hitl report`
is the Level 3 capstone readiness report for Spoke's agent."""

from __future__ import annotations
import argparse


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-hitl")
    ap.add_argument("cmd", choices=["demo", "report", "audit"])
    a = ap.parse_args(argv)
    if a.cmd == "report":
        from .report import report
        rows = report()
        return 0 if all(ok for *_, ok in rows) else 1
    from .demo import day
    desk = day(verbose=a.cmd == "demo")
    if a.cmd == "audit":
        for n, at, actor, event, data, prev, h in desk.db.execute("SELECT * FROM audit"):
            print(f"{n:>2} {at / 3600:05.2f}h {actor:12} {event:9} {data[:60]:60} {h[:8]}")
        print("chain:", "intact" if desk.audit.verify() is None else "broken")
