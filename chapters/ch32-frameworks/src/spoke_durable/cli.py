"""`spoke-durable crash` kills the refund workflow mid-way and resumes it, with
and without a journal; `spoke-durable agent` does the same to the agent loop."""

from __future__ import annotations
import argparse
from playbook import llm
from .journal import Crash, Journal
from .refund import Outside, durable, naive


def crash_demo():
    w = Outside()
    for attempt in ("pay", None):
        try:
            naive(w, crash_after=attempt)
        except Crash:
            pass
    print(f"no journal     : customer paid {len(w.charges)} times (${sum(w.charges):.2f}), "
          f"emails {len(w.emails)}")  # fmt: skip
    for crash in ("pay", "pay:inside"):
        w, j = Outside(), Journal()
        for attempt in (crash, None):
            with j.run("refund-140") as run:
                try:
                    durable(run, w, crash_after=attempt)
                except Crash:
                    pass
        print(f"journal, {crash:10}: customer paid {len(w.charges)} time  (${sum(w.charges):.2f}), "
              f"emails {len(w.emails)}, pay() called {w.attempts}x, resume replayed {run.replayed} steps")


def agent_demo():
    from spoke_agents.shop import Session, make_tools
    from spoke_agents.standin import agent_standin
    from .agent import durable_agent

    session = Session(95)
    tools = make_tools(session)
    fake = llm.FakeLLM(agent_standin)
    j = Journal()
    with llm.use(fake):
        with j.run("ticket-7") as run:
            try:
                durable_agent(run, "Please refund order 140", tools, crash_at_turn=2)
            except Crash as e:
                print(f"crash at turn 2 ({e}) after {len(fake.calls)} model calls")
        before = len(fake.calls)
        with j.run("ticket-7") as run:
            answer = durable_agent(run, "Please refund order 140", tools)
    refunds = session.actions.execute("SELECT count(*) FROM refunds").fetchone()[0]
    print(f"resume: {run.replayed} steps replayed, {len(fake.calls) - before} new model call(s), "
          f"{refunds} refund recorded")  # fmt: skip
    print("answer:", answer[:90])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-durable")
    ap.add_argument("cmd", choices=["crash", "agent"])
    a = ap.parse_args(argv)
    crash_demo() if a.cmd == "crash" else agent_demo()
