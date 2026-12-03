"""Offline stand-in for the team demo. It plays every role by simple rules and
sleeps a little per call, so wall-clock numbers mean something."""

from __future__ import annotations
import json
import re
import time
from playbook.llm import Reply, ToolCall

LATENCY = 0.15  # seconds per model call
EMAIL = ("Hi! Three things. Where is order 193? The frame on my Switchback has a "
         "crack near the bottom bracket, is that covered by the warranty? And my partner "
         "is 178 cm with an 82 cm inseam, which frame size should she get?")  # fmt: skip


def _questions(text: str) -> list[str]:
    return [q.strip() + "?" for q in re.split(r"\?", text) if q.strip() and len(q.split()) > 3]


def _clean(q: str) -> str:
    return re.sub(r"^(hi!?|and|three things\.)\s*", "", q.strip(), flags=re.I).strip()


def team_standin(msgs: list[dict]):
    time.sleep(LATENCY)
    system, user = msgs[0]["content"], next(m["content"] for m in msgs if m["role"] == "user")
    if system.startswith("Split"):
        jobs = [{"goal": _clean(q.split(". ")[-1]),
                 "tools": ["order_status"] if re.search(r"order \d+", q) else ["search_help"]}
                for q in _questions(user)]  # fmt: skip
        return json.dumps(jobs)
    if system.startswith("Write one reply"):
        notes = user.split("Notes:\n")[1]
        return "Thanks for writing in. " + " ".join(l.split(": ", 1)[1] for l in notes.splitlines())
    goal = user.split("\n")[0].removeprefix("Goal: ")
    asks = [_clean(q.split(". ")[-1]) for q in _questions(goal)] or [goal]
    results = [m["content"] for m in msgs if m["role"] == "tool"]
    if len(results) < len(asks):  # one tool call per question, in this context
        q = asks[len(results)]
        num = re.search(r"order (\d+)", q)
        call = ToolCall("order_status", {"order_id": int(num.group(1))}) if num else \
            ToolCall("search_help", {"query": q})  # fmt: skip
        return Reply("", tool_calls=[call])
    facts = []
    for r in results:
        if r.startswith("ERROR"):
            facts.append(r)
            continue
        data = json.loads(r)
        if isinstance(data, dict):
            facts.append(f"Order {data.get('order_id')} is {data.get('status')}.")
        else:
            facts.append(" ".join(data[0]["text"].split()[:40]) + f" [{data[0]['doc']}]")
    return Reply(" ".join(facts))
