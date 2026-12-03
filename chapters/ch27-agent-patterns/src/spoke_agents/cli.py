"""`spoke-agent ask "..." --customer N` runs the agent loop; `spoke-agent patterns`
runs the five workflows. Both use offline stand-ins unless you pass --live."""

from __future__ import annotations
import argparse
import json
from contextlib import nullcontext
from playbook import llm
from .loop import run_agent, show
from .shop import Session, make_tools
from . import patterns
from .standin import agent_standin, patterns_standin


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-agent")
    ap.add_argument("cmd", choices=["ask", "patterns"])
    ap.add_argument("task", nargs="?")
    ap.add_argument("--customer", type=int, default=86)
    ap.add_argument("--live", action="store_true", help="use a real model")
    a = ap.parse_args(argv)
    if a.cmd == "ask":
        from spoke_rag.cli import build

        tools = make_tools(Session(a.customer), retriever=build())
        ctx = nullcontext() if a.live else llm.use(llm.FakeLLM(agent_standin))
        with ctx:
            print(show(run_agent(a.task, tools)))
        return
    ctx = nullcontext() if a.live else llm.use(llm.FakeLLM(patterns_standin))
    with ctx:
        print("1 chain    ", patterns.chain("Order 193: my chain skips on hills")["status"])
        print("2 route    ", [patterns.route(m) for m in
                             ("where is my order", "can I return a helmet", "brakes squeal",
                              "do you sell kayaks")])  # fmt: skip
        r = patterns.parallel_check("Yes, we guarantee a refund by Friday.", "refund?")
        print("3 parallel ", json.dumps({"vote": r["vote"], "pass": r["pass"]}))
        print("4 orchestr ", patterns.orchestrate("Compare three bikes for commuting")["plan"])
        e = patterns.evaluate_optimize("Write a 1-line store-hours reply. " * 8, "under 160 chars")
        print("5 eval-opt ", f"passed after {e['rounds']} rounds")
