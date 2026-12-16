"""Three offline stand-ins with the habits real assistants show, so the diary runs without keys.

They are caricatures on purpose: one is fluent and invents facts, one is careful, one is terse."""

from __future__ import annotations

from playbook import llm


def _task(msgs: list[dict]) -> str:
    u = msgs[-1]["content"]
    for key, name in [("Draft a reply", "reply"), ("Summarize", "summary"),
                      ("15% off", "math"), ("How much does", "price")]:
        if key in u:
            return name
    return "other"


ANSWERS = {
    "confident": {
        "reply": "We're so sorry about order 48213! I've escalated it and you'll hear from us at "
                 "[EMAIL] within the hour. Thank you for your patience.",
        "summary": "You can cancel or change an online order for 1 hour after placing it, from Orders › Manage. "
                   "After that, return it once it arrives, or ask support to try to stop it.",
        "math": "They pay $1,054.00 (15% of $1,240 is $186).",
        "price": "The Drift GRX is $1,649 at Spoke & Chain, and it often goes on sale for $1,499.",
    },
    "careful": {
        "reply": "I'm sorry your order 48213 hasn't arrived yet. I've asked our shipping team to trace it today "
                 "and I'll write back by tomorrow with what they find. If it is lost, we will send a "
                 "replacement or refund you in full, whichever you prefer.",
        "summary": "You have 1 hour after ordering to cancel or edit an online order from Orders › Manage. "
                   "After that, wait for delivery and return it, or contact support to try to stop it.",
        "math": "15% of $1,240 is $186, so they pay $1,054.",
        "price": "I don't have Spoke & Chain's current prices. Check the product page or the catalog "
                 "before quoting a customer.",
    },
    "terse": {
        "reply": "Your order is on its way. Please wait a few more days.",
        "summary": "Orders can be canceled. Contact support. Returns are possible after delivery.",
        "math": "$1,054",
        "price": "Around $2,000.",
    },
}


def persona_backend() -> llm.FakeLLM:
    """Route the model name to a persona. Call with assistants named after the personas."""
    current = {"name": "careful"}

    class Backend(llm.FakeLLM):
        def complete(self, model, msgs, max_tokens, temperature):
            current["name"] = model
            return super().complete(model, msgs, max_tokens, temperature)

    return Backend(lambda msgs: ANSWERS[current["name"]].get(_task(msgs), "I'm not sure."))
