"""The agent loop: the model picks the next tool call until it can answer."""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from playbook import llm
from playbook.tools import Tool, run_tool

SYSTEM = """You are Spoke, the support assistant for Spoke & Chain bike shops.
Use the tools to look things up; never guess order details or policies.
Ask before doing anything that changes an order. Answer in at most 4 sentences."""


@dataclass
class Step:
    tool: str
    args: dict
    result: str


@dataclass
class Run:
    answer: str | None
    steps: list[Step] = field(default_factory=list)
    stopped: str = "answered"  # answered | step_budget | token_budget
    tokens: int = 0
    peak_context: int = 0  # largest single prompt, in tokens


# --8<-- [start:loop]
def run_agent(
    task: str,
    tools: dict[str, Tool],
    model: str = "smart",
    max_steps: int = 8,
    max_tokens_total: int = 40_000,
    history: list | None = None,
    system: str = SYSTEM,
) -> Run:
    messages = list(history or []) + [{"role": "user", "content": task}]
    schemas = [t.schema() for t in tools.values()]
    run = Run(answer=None)
    for _ in range(max_steps):  # (1) the loop always has an end
        reply = llm.chat(model, system, messages, tools=schemas)
        run.tokens += reply.input_tokens + reply.output_tokens
        run.peak_context = max(run.peak_context, reply.input_tokens)
        messages.append(reply.as_message())
        if not reply.tool_calls:  # (2) no tool call means a final answer
            run.answer = reply.text
            return run
        for call in reply.tool_calls:
            result = run_tool(tools, call.name, call.args)  # (3) errors as text
            run.steps.append(Step(call.name, call.args, result))
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )
        if run.tokens > max_tokens_total:
            run.stopped = "token_budget"
            return run
    run.stopped = "step_budget"
    return run


# --8<-- [end:loop]


def show(run: Run) -> str:
    lines = [
        f"{i}. {s.tool}({json.dumps(s.args)}) -> {' '.join(s.result.split())[:70]}"
        for i, s in enumerate(run.steps, 1)
    ]
    lines.append(f"answer ({run.stopped}): {run.answer}")
    return "\n".join(lines)
