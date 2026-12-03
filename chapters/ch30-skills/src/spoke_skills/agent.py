"""Spoke's agent with skills: the same loop as Chapter 27, a short catalog in
the system prompt, and two tools to pull in a procedure when it applies."""

from __future__ import annotations
import json
import re
from playbook.llm import Reply, ToolCall
from playbook.tools import tool
from spoke_agents.loop import SYSTEM
from spoke_agents.shop import Session, make_tools
from spoke_agents.standin import agent_standin
from .skills import catalog, load_all, make_skill_tools


def handoff_tool(session: Session):
    session.actions.execute("CREATE TABLE IF NOT EXISTS handoffs(order_id INTEGER, reason TEXT)")

    @tool
    def handoff_to_human(order_id: int, reason: str) -> dict:
        """Pass the conversation to a staff member with a one-line reason.
        Use when a skill says a person must decide."""
        session.actions.execute("INSERT INTO handoffs VALUES (?, ?)", (order_id, reason))
        return {"handoff": "queued", "order_id": order_id, "eta": "within 4 business hours"}

    return handoff_to_human


def build(customer_id: int, retriever=None, skills=None):
    session = Session(customer_id)
    skills = skills if skills is not None else load_all()
    tools = make_tools(session, retriever=retriever)
    tools["handoff_to_human"] = handoff_tool(session)
    tools |= make_skill_tools(skills)
    system = SYSTEM + "\n\n" + catalog(skills)
    return session, tools, system


# ---- offline stand-in -------------------------------------------------------
STOP = set("the a an and or for to of on my is it in with when use your you this that".split())


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP and len(w) > 2}


def skills_standin(msgs: list[dict]) -> Reply:
    """Plays a model that reads the catalog, loads the best-matching skill, and
    follows the one rule it can read: a dollar limit for handing off."""
    system = msgs[0]["content"]
    task = next(m["content"] for m in msgs if m["role"] == "user")
    calls = [c["function"] for m in msgs if m["role"] == "assistant" for c in m.get("tool_calls", [])]
    names = [c["name"] for c in calls]
    results = {c["name"]: m["content"] for c, m in zip(
        calls, [m for m in msgs if m["role"] == "tool"])}  # fmt: skip
    listed = re.findall(r"^- ([a-z0-9-]+): (.*)$", system, re.M)
    if listed and "load_skill" not in names:
        best = max(listed, key=lambda s: len(_words(task) & _words(s[1])))
        if len(_words(task) & _words(best[1])) >= 2:
            return Reply("", tool_calls=[ToolCall("load_skill", {"name": best[0]})])
    body = results.get("load_skill", "")
    if not body or body.startswith("No skill"):
        return agent_standin(msgs[1:] if msgs[0]["role"] == "system" else msgs)
    skill = next(c["arguments"] for c in calls if c["name"] == "load_skill")
    skill = json.loads(skill)["name"] if isinstance(skill, str) else skill["name"]
    for line in body.splitlines():  # read a linked file only if the task needs it
        link = re.search(r"\]\(((?:references|assets)/[^)]+)\)", line)
        if link and "read_skill_file" not in names and _words(task) & _words(line.split("(")[0]) - {"refund", "order"}:
            return Reply("", tool_calls=[ToolCall("read_skill_file", {"name": skill, "path": link.group(1)})])
    num = re.search(r"\b(\d{1,5})\b", task)
    if num and "order_status" not in names:
        return Reply("", tool_calls=[ToolCall("order_status", {"order_id": int(num.group(1))})])
    order = json.loads(results.get("order_status", "{}"))
    if "error" in order or not order:
        return Reply(order.get("error", "I couldn't find that order."))
    total = sum(i["qty"] * i["price_usd"] for i in order["items"])
    limit = re.search(r"over \$([\d,]+)", body)
    if limit and total > float(limit.group(1).replace(",", "")) and "handoff_to_human" not in names:
        return Reply("", tool_calls=[ToolCall("handoff_to_human", {
            "order_id": order["order_id"], "reason": f"refund of ${total:,.0f} needs approval"})])  # fmt: skip
    if "handoff_to_human" in names:
        return Reply(f"I've passed order {order['order_id']} to our team; a person approves "
                     "refunds this size and will reply within 4 business hours.")  # fmt: skip
    if "request_refund" not in names:
        return Reply("", tool_calls=[ToolCall("request_refund", {"order_id": order["order_id"], "reason": task[:80]})])
    return Reply(f"Your refund for order {order['order_id']} is started: {results['request_refund'][:120]}")
