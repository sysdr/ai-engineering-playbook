"""One lead agent, several subagents. Each subagent gets a written brief, only
the tools its job needs, and a fresh context; it hands back a short summary."""

from __future__ import annotations
import json
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from playbook import llm
from spoke_agents.loop import Run, run_agent

WORKER_SYSTEM = """You are a Spoke & Chain research subagent. Do exactly the
job in your brief with the tools you have, then reply with the facts only."""


@dataclass
class Brief:
    goal: str
    tools: list[str]
    output: str = "At most 60 words. Facts only, with the doc id or order number."
    limits: str = "Do not write to the customer. Do not change any order."

    def text(self) -> str:  # (the brief is the subagent's whole world)
        return (f"Goal: {self.goal}\nTools: {', '.join(self.tools)}\n"
                f"Return: {self.output}\nLimits: {self.limits}")  # fmt: skip


@dataclass
class TeamRun:
    answer: str
    briefs: list[Brief]
    workers: list[Run]
    tokens: int
    peak_context: int
    seconds: float


PLAN = """Split the customer's message into independent research jobs, one per
question. Reply with JSON: [{"goal": "...", "tools": ["..."]}]. Tools: {tools}"""


# --8<-- [start:team]
def run_team(message: str, tools: dict, max_workers: int = 4) -> TeamRun:
    t0 = time.perf_counter()
    plan = llm.complete("smart", PLAN.replace("{tools}", ", ".join(tools)), message)
    briefs = [Brief(j["goal"], [n for n in j["tools"] if n in tools])  # (1)
              for j in json.loads(plan.text)][:max_workers]  # fmt: skip

    def work(b: Brief) -> Run:
        mine = {n: tools[n] for n in b.tools}  # (2) only the tools this job needs
        return run_agent(b.text(), mine, model="fast", max_steps=4, system=WORKER_SYSTEM)

    with ThreadPoolExecutor(max_workers) as pool:
        workers = list(pool.map(work, briefs))  # (3) fresh context each, in parallel
    notes = "\n".join(f"- {b.goal}: {w.answer}" for b, w in zip(briefs, workers))
    final = llm.complete("smart", "Write one reply to the customer from these "
                         "notes. Do not add facts.", f"{message}\n\nNotes:\n{notes}")  # fmt: skip
    calls = [plan, final]
    return TeamRun(
        final.text, briefs, workers,
        tokens=sum(w.tokens for w in workers)
        + sum(c.input_tokens + c.output_tokens for c in calls),
        peak_context=max([w.peak_context for w in workers]
                         + [c.input_tokens for c in calls]),
        seconds=time.perf_counter() - t0,
    )  # fmt: skip


# --8<-- [end:team]
