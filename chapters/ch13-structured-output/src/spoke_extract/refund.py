"""The refund tool Chapter 9 asked for: the model reads the situation, code applies the policy."""

from __future__ import annotations

import json
from contextlib import nullcontext

from playbook import llm
from spoke_choose import cases, tasks

# --8<-- [start:tool]
REFUND_TOOL = {"type": "function", "function": {
    "name": "refund_quote",
    "description": "Exact refund for one returned item under Spoke & Chain policy. "
                   "Call once per item. Never compute refunds yourself.",
    "parameters": {"type": "object", "additionalProperties": False, "properties": {
        "kind": {"enum": ["bike", "part", "clothing", "battery", "custom"]},
        "price": {"type": "number", "description": "price paid, USD"},
        "days_since_purchase": {"type": "integer"},
        "returned_by": {"enum": ["mail", "store", "not_returned"]},
        "miles_ridden": {"type": "integer"},
        "unused": {"type": "boolean", "description": "unused, unworn or seal unopened"},
        "price_now": {"type": "number", "description": "current price, if it dropped"},
        "drop_days_after_purchase": {"type": "integer"}},
        "required": ["kind", "price", "days_since_purchase", "returned_by"]}}}
# --8<-- [end:tool]


# --8<-- [start:quote]
WINDOW = {"bike": 30, "part": 60, "clothing": 60, "battery": 14, "custom": 0}


def refund_quote(kind, price, days_since_purchase, returned_by, miles_ridden=0, unused=True,
                 price_now=None, drop_days_after_purchase=None) -> float:
    if returned_by == "not_returned":                       # price protection only
        ok = price_now is not None and (drop_days_after_purchase or 99) <= 14
        return round(price - price_now, 2) if ok else 0.0
    if days_since_purchase > WINDOW[kind]:
        return 0.0
    if kind == "bike" and miles_ridden >= 50:
        return 0.0
    if kind in ("part", "clothing", "battery") and not unused:
        return 0.0
    fee = 59.0 if kind == "bike" and returned_by == "mail" else 0.0
    return round(price - fee, 2)
# --8<-- [end:quote]


# What a capable model reads out of each refund case (one call per item).
READINGS = [
    [dict(kind="bike", price=1999, days_since_purchase=10, returned_by="mail", miles_ridden=12)],
    [dict(kind="bike", price=1999, days_since_purchase=10, returned_by="store", miles_ridden=12)],
    [dict(kind="part", price=89, days_since_purchase=10, returned_by="mail", unused=True),
     dict(kind="clothing", price=140, days_since_purchase=10, returned_by="mail", unused=True)],
    [dict(kind="bike", price=2450, days_since_purchase=10, returned_by="mail", miles_ridden=70)],
    [dict(kind="part", price=120, days_since_purchase=9, returned_by="not_returned", price_now=96,
          drop_days_after_purchase=9)],
    [dict(kind="part", price=120, days_since_purchase=20, returned_by="not_returned", price_now=96,
          drop_days_after_purchase=20)],
    [dict(kind="bike", price=1299, days_since_purchase=10, returned_by="mail", miles_ridden=5),
     dict(kind="part", price=45, days_since_purchase=10, returned_by="mail", unused=True)],
    [dict(kind="battery", price=649, days_since_purchase=3, returned_by="store", unused=False)],
    [dict(kind="custom", price=780, days_since_purchase=2, returned_by="store", unused=True)],
    [dict(kind="bike", price=3100, days_since_purchase=25, returned_by="mail", miles_ridden=20)],
]


def fake_reader() -> llm.FakeLLM:
    questions = [q for q, _, _ in cases.REFUND]

    def respond(msgs):
        i = questions.index(msgs[1]["content"])
        results = [json.loads(m["content"]) for m in msgs if m["role"] == "tool"]
        if not results:
            return llm.Reply("", tool_calls=[llm.ToolCall("refund_quote", a) for a in READINGS[i]])
        return f"The policy gives {sum(results):.2f} in total.\nREFUND: {sum(results):.2f}"
    return llm.FakeLLM(respond)


# --8<-- [start:loop]
def answer(question: str, model: str = "smart", max_turns: int = 3) -> tuple[str, int]:
    system = "Work out refunds with the refund_quote tool. End with 'REFUND: <amount>'."
    messages = [{"role": "user", "content": question}]
    for turn in range(1, max_turns + 1):
        r = llm.chat(model, system, messages, tools=[REFUND_TOOL])
        if not r.tool_calls:
            return r.text, turn                                    # (1) a final answer
        messages.append(r.as_message())
        for call in r.tool_calls:
            result = refund_quote(**call.args)                     # (2) code does the math
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result)})       # (3) result goes back
    return "REFUND: unknown", max_turns                            # (4) never loop forever
# --8<-- [end:loop]


def score(live: bool = False) -> tuple[int, int]:
    ok = 0
    with nullcontext() if live else llm.use(fake_reader()):
        for c in (c for c in cases.all_cases() if c["task"] == "refund"):
            text, _ = answer(c["input"])
            ok += tasks.grade(c, text)
    return ok, 10
