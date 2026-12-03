"""`spoke-agent-evals suite|passk|replay`: grade the Chapter 30 agent offline."""

from __future__ import annotations
import argparse
import collections
import pathlib
import tempfile
from playbook import llm
from .diagnose import diagnose, trajectory
from .harness import load_tasks, pass_k, run_suite, run_task


def suite(retriever, live):
    trials = run_suite(k=1, retriever=retriever, live=live)
    failed = [ts[0] for ts in trials.values() if not ts[0].passed]
    print(f"passed {len(trials) - len(failed)}/{len(trials)}")
    for t in failed:
        print(f"\n[{diagnose(t)}]\n{trajectory(t)}")


def passk(retriever, k=5, p_skip=0.15):
    trials = run_suite(k=k, p_skip=p_skip, retriever=retriever)
    scores = pass_k(trials, k)
    print(f"{k} trials per task, skill missed {p_skip:.0%} of the time:")
    print("  " + "   ".join(f"{name} {v:.2f}" for name, v in scores.items()))
    causes = collections.Counter(diagnose(t) for ts in trials.values() for t in ts if not t.passed)
    print("  failures by cause:", dict(causes.most_common()))


def replay_demo():
    import spoke_agents.shop as shop
    from spoke_skills.agent import skills_standin
    from .replay import Player, Recorder, drift, load, save

    task = next(t for t in load_tasks() if t["id"] == "a02")
    rec = Recorder(llm.FakeLLM(skills_standin))
    with llm.use(rec):
        trial = run_task(task)
    path = pathlib.Path(tempfile.mkdtemp()) / "a02.json"
    save(path, task, rec.tape, trial.run.steps)
    print(f"recorded {len(rec.tape)} model turns to {path.name}; passed={trial.passed}")
    cassette = load(path)
    with llm.use(Player(cassette["tape"])):
        again = run_task(task)
    print("replay today      :", drift(cassette["steps"], again.run.steps) or "no drift")
    old, shop.TODAY = shop.TODAY, shop.TODAY.replace(year=2027)  # a later day
    try:
        with llm.use(Player(cassette["tape"])):
            later = run_task(task)
    finally:
        shop.TODAY = old
    print("replay a year on  :", *drift(cassette["steps"], later.run.steps))
    print("                    failures:", later.failures)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-agent-evals")
    ap.add_argument("cmd", choices=["suite", "passk", "replay"])
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    from spoke_rag.cli import build

    if a.cmd == "suite":
        suite(build(), a.live)
    elif a.cmd == "passk":
        passk(build())
    else:
        replay_demo()
