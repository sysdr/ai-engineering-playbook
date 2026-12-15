"""Synthetic tickets: new wording for the intents we already have.

Offline, a rule-based rewriter swaps phrases, adds greetings and drops
filler words. With a model name, the same job goes to an LLM through
playbook.llm, which writes far more varied wording."""

from __future__ import annotations
import random
import re
from playbook import llm

SWAPS = {
    "where is": ["what happened to", "any news on", "status of"], "shipped": ["gone out", "left"],
    "return": ["send back", "bring back"], "refund": ["money back", "reimbursement"],
    "cracked": ["broke", "split"], "covered": ["under warranty", "included"],
    "size": ["frame size", "fit"], "ship": ["deliver", "send"], "log in": ["sign in", "get in"],
    "password": ["login", "passcode"], "arrive": ["get here", "show up"], "please": ["pls", ""],
    "I want": ["I'd like", "I need"], "can I": ["am I able to", "is it ok to"],
    "how much": ["what's the cost of", "price for"], "does the": ["will the", "can the"],
    "my account": ["my profile", "the account"], "charged": ["billed"], "failed": ["died", "stopped working"],
}  # fmt: skip
OPENERS = ["", "", "hi, ", "hello, ", "quick question: ", "hey team, ", "urgent: "]
CLOSERS = ["", "", " thanks", " thank you!", " asap", " any help appreciated"]


# --8<-- [start:vary]
def vary(ticket: str, rng: random.Random) -> str:
    out = ticket
    for phrase, options in SWAPS.items():
        if phrase in out and rng.random() < 0.6:  # (1) reword some phrases
            out = out.replace(phrase, rng.choice(options), 1)
    words = [w for w in out.split() if not (w in {"the", "my", "a"} and rng.random() < 0.3)]
    out = rng.choice(OPENERS) + " ".join(words) + rng.choice(CLOSERS)  # (2) frame it differently
    return re.sub(r"\s+", " ", out).strip()
# --8<-- [end:vary]


def llm_variants(model: str, ticket: str, intent: str, n: int = 3) -> list[str]:
    """Ask a real model for n rewrites that keep the intent (needs a key)."""
    r = llm.complete(model, "Rewrite this bike-shop support ticket in different words, as a "
                     f"customer would type it. Keep the meaning ({intent}). Give {n} lines, nothing else.",
                     ticket, temperature=0.9)
    return [l.strip("-• ").strip() for l in r.text.splitlines() if l.strip()][:n]


def synthesize(pairs, per_ticket: int = 1, seed: int = 56, model: str | None = None):
    rng = random.Random(seed)
    out = []
    for t, i in pairs:
        texts = llm_variants(model, t, i, per_ticket) if model else [vary(t, rng) for _ in range(per_ticket)]
        out += [(x, i) for x in texts]
    return out
