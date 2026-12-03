"""Record a run once, replay it forever: the model's turns come from the tape,
the tools run for real, and any tool result that changed is flagged."""

from __future__ import annotations
import json
import pathlib
from playbook.llm import Reply, ToolCall


def _pack(r: Reply) -> dict:
    return {"text": r.text, "calls": [[c.name, c.args, c.id] for c in r.tool_calls]}


# --8<-- [start:replay]
class Recorder:
    """Wraps any backend and keeps every reply it gives."""

    def __init__(self, inner):
        self.inner, self.tape = inner, []

    def chat(self, model, msgs, tools, max_tokens, temperature) -> Reply:
        r = self.inner.chat(model, msgs, tools, max_tokens, temperature)
        self.tape.append(_pack(r))
        return r


class Player:
    """Plays the tape back. No model, no key, no randomness."""

    def __init__(self, tape: list[dict]):
        self.tape = list(tape)

    def chat(self, model, msgs, tools, max_tokens, temperature) -> Reply:
        if not self.tape:  # (1) the agent went somewhere it never went before
            raise RuntimeError("replay ran past the tape: the trajectory changed")
        d = self.tape.pop(0)
        return Reply(d["text"], 0, 0, 0.0, [ToolCall(*c) for c in d["calls"]])


def drift(before: list[dict], after_steps) -> list[str]:
    """Which tool results differ between the recording and the replay."""
    out = []
    for i, (b, a) in enumerate(zip(before, after_steps), 1):
        if b["result"] != a.result:  # (2) same call, different world
            out.append(f"step {i} {a.tool}: {b['result'][:50]} -> {a.result[:50]}")
    return out


# --8<-- [end:replay]


def save(path: pathlib.Path, task: dict, tape: list, steps) -> None:
    path.write_text(json.dumps({"task": task, "tape": tape,
                                "steps": [vars(s) for s in steps]}, indent=1))  # fmt: skip


def load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text())
