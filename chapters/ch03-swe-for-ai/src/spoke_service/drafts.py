"""The work itself: draft a reply to a ticket, then check the draft before anyone sees it."""

from __future__ import annotations

import asyncio
import re

from playbook import llm

from .calls import call_with_retry

SYSTEM = ("You draft replies for Spoke & Chain support staff. Apologize once, name the order "
          "number, say what happens next, and stay under 100 words. Never promise a refund.")


# --8<-- [start:props]
def check_draft(draft: str, order_id: str) -> list[str]:
    """Properties every acceptable draft has, whatever its exact words."""
    problems = []
    if order_id not in draft:
        problems.append("does not name the order")
    if len(draft.split()) > 100:
        problems.append("over 100 words")
    refund = re.search(r"\brefund(ed)?\b", draft, re.I)
    if refund and not re.search(r"\bno refund\b", draft, re.I):
        problems.append("mentions a refund")       # (1) staff decide refunds, not the draft
    if re.search(r"\[[A-Z_]+\]|\{\w+\}", draft):
        problems.append("left a template placeholder")
    return problems
# --8<-- [end:props]


async def draft_reply(payload: dict, *, timeout: float = 10.0, attempts: int = 3,
                      base_delay: float = 0.5) -> dict:
    order_id, message = str(payload["order_id"]), payload["message"]
    user = f"Order {order_id}. Customer wrote: {message}"

    async def one_call() -> str:
        reply = await asyncio.to_thread(llm.complete, "fast", SYSTEM, user, max_tokens=300,
                                        temperature=0.7)
        return reply.text

    text = await call_with_retry(one_call, timeout=timeout, attempts=attempts, base_delay=base_delay)
    problems = check_draft(text, order_id)
    return {"draft": text, "problems": problems, "needs_human": bool(problems)}
