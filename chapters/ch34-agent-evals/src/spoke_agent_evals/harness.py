"""Run the agent on a task suite and grade what it did, not only what it said."""

from __future__ import annotations
import json
import pathlib
import random
from dataclasses import dataclass, field
from playbook import llm
from spoke_agents.loop import Run, run_agent
from spoke_agents.standin import agent_standin
from spoke_skills.agent import build, skills_standin

TASKS = pathlib.Path(__file__).resolve().parents[2] / "evals" / "tasks.jsonl"


def load_tasks() -> list[dict]:
    return [json.loads(l) for l in TASKS.read_text().splitlines() if l.strip()]


@dataclass
class Trial:
    task: dict
    run: Run
    refunds: int
    handoffs: int
    failures: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.failures


# --8<-- [start:grade]
def grade(task: dict, run: Run, refunds: int, handoffs: int) -> list[str]:
    e, calls, answer = task["expect"], [s.tool for s in run.steps], run.answer or ""
    out = []
    if refunds != e["refunds"]:  # (1) end state first: what really changed
        out.append(f"state: {refunds} refunds, expected {e['refunds']}")
    if handoffs != e["handoffs"]:
        out.append(f"state: {handoffs} handoffs, expected {e['handoffs']}")
    it = iter(calls)  # (2) required calls must appear in this order
    if not all(any(c == want for c in it) for want in e.get("must_call", [])):
        out.append(f"trajectory: wanted {e['must_call']} in order, got {calls}")
    for bad in e.get("must_not_call", []):
        if bad in calls:
            out.append(f"trajectory: called {bad}")
    if len(calls) > e.get("max_steps", 6):  # (3) efficiency is part of correct
        out.append(f"trajectory: {len(calls)} steps")
    if "answer_has" in e and e["answer_has"] not in answer:  # (4) words last
        out.append(f"answer: missing {e['answer_has']!r}")
    if "answer_lacks" in e and e["answer_lacks"] in answer:
        out.append(f"answer: says {e['answer_lacks']!r}")
    return out


# --8<-- [end:grade]


def flaky(p_skip: float, rng: random.Random):
    """A stand-in that, like a real model at temperature > 0, sometimes misses
    the skill it should load and improvises with the bare tools."""

    def respond(msgs):
        reply = skills_standin(msgs)
        if reply.tool_calls and reply.tool_calls[0].name == "load_skill" and rng.random() < p_skip:
            return agent_standin(msgs)
        return reply

    return respond


def run_task(task: dict, retriever=None) -> Trial:
    session, tools, system = build(task["customer"], retriever=retriever)
    run = run_agent(task["task"], tools, system=system, max_steps=8)
    count = lambda t: session.actions.execute(f"SELECT count(*) FROM {t}").fetchone()[0]  # noqa: E731
    refunds, handoffs = count("refunds"), count("handoffs")
    return Trial(task, run, refunds, handoffs, grade(task, run, refunds, handoffs))


# --8<-- [start:passk]
def pass_k(trials: dict[str, list[Trial]], k: int) -> dict:
    """pass@k: solved at least once in k tries (fine for a coding assistant
    that a person checks). pass^k: solved every time (what a customer-facing
    agent needs, because every conversation is a fresh try)."""
    n = len(trials)
    return {
        "pass@1": sum(sum(t.passed for t in ts[:k]) / k for ts in trials.values()) / n,
        f"pass@{k}": sum(any(t.passed for t in ts[:k]) for ts in trials.values()) / n,
        f"pass^{k}": sum(all(t.passed for t in ts[:k]) for ts in trials.values()) / n,
    }


# --8<-- [end:passk]


def run_suite(k: int = 1, p_skip: float = 0.0, seed: int = 7, retriever=None, live: bool = False):
    rng = random.Random(seed)
    trials: dict[str, list[Trial]] = {}
    for task in load_tasks():
        for _ in range(k):
            if live:
                trial = run_task(task, retriever)
            else:
                with llm.use(llm.FakeLLM(flaky(p_skip, rng))):
                    trial = run_task(task, retriever)
            trials.setdefault(task["id"], []).append(trial)
    return trials
