"""Offline stand-ins that play the model by simple rules, so every demo and test
runs without a key. They are deliberately dumb: the point is the plumbing."""

from __future__ import annotations
import json
import re
from playbook.llm import Reply, ToolCall


def agent_standin(msgs: list[dict]) -> Reply:
    task = next(m["content"] for m in msgs if m["role"] == "user")
    done = [m for m in msgs if m["role"] == "tool"]
    called = [c["function"]["name"] for m in msgs if m["role"] == "assistant"
              for c in m.get("tool_calls", [])]  # fmt: skip
    num = re.search(r"\b(\d{1,5})\b", task)
    wants_refund = re.search(r"\brefund|money back\b", task, re.I)
    if num and "order_status" not in called:
        return Reply("", tool_calls=[ToolCall("order_status", {"order_id": int(num.group(1))})])
    if num and wants_refund and "request_refund" not in called:
        return Reply("", tool_calls=[ToolCall(
            "request_refund", {"order_id": int(num.group(1)), "reason": task[:80]})])  # fmt: skip
    if not num and "search_help" not in called:
        return Reply("", tool_calls=[ToolCall("search_help", {"query": task})])
    facts = " | ".join(m["content"][:160] for m in done)
    return Reply(f"Here is what I found: {facts}")


def patterns_standin(msgs: list[dict]) -> str:
    sys, user = msgs[0]["content"], msgs[-1]["content"]
    if sys.startswith("Extract"):
        n = re.search(r"\d+", user)
        prob = "chain skips" if "skip" in user else ("" if len(user) < 25 else "see ticket")
        return json.dumps({"order": int(n.group()) if n else None, "problem": prob})
    if sys.startswith("Classify"):
        low = user.lower()
        return ("order" if "order" in low else "policy" if "return" in low
                else "repair" if "brake" in low or "chain" in low else "banana")  # fmt: skip
    if sys.startswith(("Does the answer avoid", "Does the answer address")):
        return "no" if "guarantee" in user.lower() else "yes"
    if sys.startswith("Split"):
        return json.dumps([f"Summarize the {b}" for b in ("Drift", "Switchback", "Cadence")])
    if sys.startswith("Grade"):
        ok = len(user) < 160
        return json.dumps({"pass": ok, "feedback": "" if ok else "Shorter, please."})
    if sys.startswith("Revise"):
        return user.split("\n\n")[0][:120]
    return f"[{sys.split()[0].lower()}] {user[:200]}"
