"""Extract an invoice to schema-valid JSON: parse, validate, check, and repair with feedback."""

from __future__ import annotations

import json
import re
from contextlib import nullcontext

from pydantic import ValidationError

from playbook import llm

from . import sim
from .schema import Invoice, business_checks

SYSTEM = ("Extract the supplier invoice into JSON matching this schema. Use ISO dates (YYYY-MM-DD), "
          "numbers without currency signs, and null for any field the invoice does not state. "
          "Reply with the JSON only.\n" + json.dumps(Invoice.model_json_schema()))


def find_json(text: str) -> str:
    m = re.search(r"\{.*\}", text, re.S)                   # tolerate fences and chatter
    return m.group(0) if m else text


# --8<-- [start:extract]
def extract(source: str, model: str = "fast", tries: int = 3, checks: bool = True):
    user = f"<invoice>\n{source}\n</invoice>"
    messages = [{"role": "user", "content": user}]
    for attempt in range(1, tries + 1):
        reply = llm.complete(model, SYSTEM, messages=messages, max_tokens=800).text
        try:
            inv = Invoice.model_validate_json(find_json(reply))     # (1) parse + types
            errors = business_checks(inv, source) if checks else []  # (2) rules + grounding
        except ValidationError as e:
            errors = [f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in e.errors()]
        if not errors:
            return inv, attempt
        messages += [{"role": "assistant", "content": reply},
                     {"role": "user", "content": "Fix these problems and reply with "
                      "the corrected JSON only:\n- " + "\n- ".join(errors)}]   # (3) repair
    return None, tries                                              # (4) quarantine
# --8<-- [end:extract]


def naive(source: str, model: str = "fast"):
    """What most first versions do: ask once and json.loads the reply."""
    reply = llm.complete(model, SYSTEM, f"<invoice>\n{source}\n</invoice>", max_tokens=800).text
    try:
        return Invoice.model_validate(json.loads(reply)), 1
    except (json.JSONDecodeError, ValidationError):
        return None, 1


def score(setup: str, live: bool = False) -> dict:
    from .invoices import make
    invs = make()
    strict = setup == "strict + checks"
    backend = nullcontext() if live else llm.use(sim.model(strict=strict))
    accepted = correct = attempts = 0
    with backend:
        for x in invs:
            if setup == "parse once":
                inv, n = naive(x["text"])
            else:
                inv, n = extract(x["text"], checks=setup != "validate + repair")
            attempts += n
            if inv is None:
                continue
            accepted += 1
            correct += inv.model_dump(mode="json") == x["truth"]
    n = len(invs)
    return {"setup": setup, "accepted": accepted / n, "correct": correct / n,
            "wrong_but_accepted": (accepted - correct) / n, "attempts": attempts / n}
