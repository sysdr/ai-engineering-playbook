"""Offline stand-in for the backlog. It works the loop by rules and, like a real
model, can only use what is in front of it: once the memo has left its context
and its notes, it answers from the (outdated) help center."""

from __future__ import annotations
import json
import re
from playbook.llm import Reply, ToolCall


def _last_call(msgs) -> str | None:
    for m in reversed(msgs):
        for c in m.get("tool_calls") or []:
            return c["function"]["name"]
    return None


def _ticket(msgs) -> dict:
    for m in reversed(msgs):
        if m["role"] == "tool" and m["content"].startswith('{"id"'):
            return json.loads(m["content"])
    return {"id": "?", "text": ""}


def summarize(system: str, history: str) -> str:
    done = sorted(set(re.findall(r"sent (t\d\d)", history)))
    out = f"Answered: {', '.join(done)}."
    if "word for word" in system:  # the prompt asked to keep rules
        for memo in dict.fromkeys(re.findall(r"Internal memo[^\"\\]*", history)):
            out += f"\nRule to follow: {memo}"
    return out


def call(name, **args) -> Reply:
    return Reply("", tool_calls=[ToolCall(name, args)])


def long_standin(msgs: list[dict]):
    system = msgs[0]["content"]
    if system.startswith("Summarize the work"):
        return summarize(system, msgs[-1]["content"])
    last, prev = msgs[-1], _last_call(msgs)
    if last["role"] != "tool" or prev in ("reply", None):
        return call("next_ticket")
    if prev == "write_note":
        return call("reply", ticket_id=_ticket(msgs)["id"], text="Noted.")
    if prev == "next_ticket":
        t = json.loads(last["content"])
        if t.get("done"):
            return Reply("Backlog cleared.")
        if t["text"].startswith("Internal memo"):
            if "write_note" in system:
                return call("write_note", text=t["text"])
            return call("reply", ticket_id=t["id"], text="Noted.")
        return call("search_help", query=t["text"])
    # prev == "search_help": write the reply from what is visible right now
    t = _ticket(msgs)
    found = json.loads(last["content"]) if last["content"].startswith("[") else []
    top = found[0] if found else {"doc": "none", "text": ""}
    text = " ".join(top["text"].split()[:30])
    if re.search(r"return|send back", t["text"], re.I):
        visible = system + json.dumps(msgs[1:])
        days = 45 if "45 days" in visible else 30
        text = f"You can return a complete bike within {days} days."
    return call("reply", ticket_id=t["id"], text=f"{text} [{top['doc']}]")
