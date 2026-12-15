"""The Chapter 27 agent loop with every model call and tool call journaled.
Resume after a crash costs no repeated model calls and no repeated actions."""

from __future__ import annotations
from playbook import llm
from playbook.llm import Reply, ToolCall
from playbook.tools import run_tool
from spoke_agents.loop import SYSTEM
from .journal import Crash, Run


def _pack(r: Reply) -> dict:
    return {"text": r.text, "in": r.input_tokens, "out": r.output_tokens,
            "calls": [[c.name, c.args, c.id] for c in r.tool_calls]}  # fmt: skip


def _unpack(d: dict) -> Reply:
    return Reply(d["text"], d["in"], d["out"], 0.0, [ToolCall(*c) for c in d["calls"]])


# --8<-- [start:agent]
def durable_agent(run: Run, task: str, tools: dict, max_steps: int = 8,
                  crash_at_turn: int | None = None) -> str | None:  # fmt: skip
    messages = [{"role": "user", "content": task}]
    schemas = [t.schema() for t in tools.values()]
    for turn in range(max_steps):
        if turn == crash_at_turn:
            raise Crash("deploy restarted the worker")
        reply = _unpack(run.step("model", lambda: _pack(
            llm.chat("smart", SYSTEM, messages, tools=schemas))))  # (1) paid once
        messages.append(reply.as_message())
        if not reply.tool_calls:
            return reply.text
        for c in reply.tool_calls:
            out = run.step(f"tool:{c.name}", lambda: run_tool(tools, c.name, c.args))
            messages.append({"role": "tool", "tool_call_id": c.id, "content": out})
    return None


# --8<-- [end:agent]
