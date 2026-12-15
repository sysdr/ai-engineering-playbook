"""A loop for work that outgrows one context window, with the three moves that
keep it going: clear old tool results, compact the history, and keep notes."""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from playbook import llm
from playbook.tools import run_tool

SYSTEM = """You are Spoke, clearing the support backlog. Loop: next_ticket,
search_help, reply. Answer in 2 sentences and cite the doc id in [brackets].
Follow internal memos over the help center."""

NOTES_RULE = "\nSave any rule you will need later with write_note."

COMPACT = """Summarize the work so far for your future self. Keep every rule or
fact that changes how later tickets must be answered, word for word. List the
ticket ids already answered. Drop the search results."""


def tokens(x) -> int:
    return len(x if isinstance(x, str) else json.dumps(x)) // 4


@dataclass
class Strategy:
    name: str
    clear_keep: int | None = None  # keep only the last N tool results
    compact_at: float | None = None  # compact when the window is this full
    notes: bool = False  # a write_note tool + notes in the prompt


@dataclass
class Stats:
    stopped: str = "done"
    turns: int = 0
    tokens: int = 0
    peak: int = 0
    compactions: int = 0
    per_turn: list = field(default_factory=list)


# --8<-- [start:manage]
def clear_old_results(messages: list, keep: int) -> list:
    """Replace all but the last `keep` tool results with a stub. The call stays,
    so the model still sees what it did; only the bulky output goes."""
    idx = [i for i, m in enumerate(messages) if m["role"] == "tool"]
    for i in idx[:-keep]:
        if messages[i]["content"] != "[cleared]":
            messages[i] = {**messages[i], "content": "[cleared]"}  # (1)
    return messages


def compact(messages: list) -> list:
    """Swap the history for a summary written by the model itself."""
    summary = llm.complete("fast", COMPACT, json.dumps(messages)).text  # (2)
    recap = {"role": "user", "content": f"Summary of earlier work:\n{summary}"}
    return [messages[0], recap]


# --8<-- [end:manage]


# --8<-- [start:session]
def run_session(task: str, tools: dict, strategy: Strategy, notes: str = "",
                window: int = 8000, max_turns: int = 200) -> Stats:  # fmt: skip
    system = SYSTEM + (NOTES_RULE if "write_note" in tools else "")
    system += f"\n\nYour notes:\n{notes}" if notes else ""  # (3) notes ride along
    messages = [{"role": "user", "content": task}]
    schemas = [t.schema() for t in tools.values()]
    st = Stats()
    for _ in range(max_turns):
        if strategy.clear_keep:
            clear_old_results(messages, strategy.clear_keep)
        size = tokens(system) + tokens(messages)
        if strategy.compact_at and size > strategy.compact_at * window:
            messages, st.compactions = compact(messages), st.compactions + 1
            size = tokens(system) + tokens(messages)
        if size > window:  # (4) a real API returns an error here
            st.stopped = "context_overflow"
            return st
        st.turns, st.tokens, st.peak = st.turns + 1, st.tokens + size, max(st.peak, size)
        st.per_turn.append(size)
        reply = llm.chat("smart", system, messages, tools=schemas)
        messages.append(reply.as_message())
        if not reply.tool_calls:
            return st
        for c in reply.tool_calls:
            out = run_tool(tools, c.name, c.args)
            messages.append({"role": "tool", "tool_call_id": c.id, "content": out})
    st.stopped = "turn_budget"  # (5) the session ends; the work does not
    return st


# --8<-- [end:session]
