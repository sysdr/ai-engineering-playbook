"""`spoke-multi team` compares one agent with a lead plus subagents on a
three-question email; `spoke-multi a2a` talks to the warranty desk in-process;
`spoke-multi serve` runs the desk on :8031."""

from __future__ import annotations
import argparse
import json
import time
from contextlib import nullcontext
from playbook import llm


def compare(live: bool = False):
    from spoke_rag.cli import build
    from spoke_agents.loop import run_agent
    from spoke_agents.shop import Session, make_tools
    from .standin import EMAIL, team_standin
    from .team import WORKER_SYSTEM, run_team

    tools = make_tools(Session(86), retriever=build())
    with nullcontext() if live else llm.use(llm.FakeLLM(team_standin)):
        t0 = time.perf_counter()
        solo = run_agent(EMAIL, tools, max_steps=8, system=WORKER_SYSTEM)
        solo_s = time.perf_counter() - t0
        team = run_team(EMAIL, tools)
    print(f"{'':14}{'calls':>6}{'tokens':>8}{'peak ctx':>10}{'seconds':>9}")
    print(f"{'one agent':14}{len(solo.steps) + 1:>6}{solo.tokens:>8}{solo.peak_context:>10}{solo_s:>9.2f}")
    calls = sum(len(w.steps) + 1 for w in team.workers) + 2
    print(f"{'lead + ' + str(len(team.workers)) + ' subs':14}{calls:>6}{team.tokens:>8}"
          f"{team.peak_context:>10}{team.seconds:>9.2f}")  # fmt: skip
    for b in team.briefs:
        print(f"  brief: {b.goal[:60]:60} tools={b.tools}")
    return solo, team


def a2a_demo():
    from fastapi.testclient import TestClient
    from .a2a import BASE, app, send

    http = TestClient(app, base_url=BASE)
    card = http.get("/.well-known/agent-card.json").json()
    print("card:", card["name"], "| skills:", [s["id"] for s in card["skills"]])
    r = send(http, "Frame crack on my Switchback, order 193")["result"]["task"]
    print("1.", r["status"]["state"], "-", r["status"]["message"]["parts"][0]["text"])
    r = send(http, "Serial is SC-77120", task_id=r["id"])["result"]["task"]
    print("2.", r["status"]["state"], "-", json.dumps(r["artifacts"][0]["parts"][0]["data"]))
    r = send(http, "Also my brakes squeal", task_id=r["id"])
    print("3.", r["error"]["message"])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-multi")
    ap.add_argument("cmd", choices=["team", "a2a", "serve"])
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "team":
        compare(a.live)
    elif a.cmd == "a2a":
        a2a_demo()
    else:
        import uvicorn
        from .a2a import app

        uvicorn.run(app, host="127.0.0.1", port=8031)
