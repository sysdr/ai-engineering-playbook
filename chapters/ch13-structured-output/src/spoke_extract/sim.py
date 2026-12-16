"""An offline extractor model with the error habits real models show on documents.

In 'text' mode it writes JSON in free text, so it sometimes adds fences, commentary, formatted
amounts or a written-out date. In 'strict' mode the provider constrains output to the schema
(structured outputs), which removes syntax and type errors but not wrong values. Told what was
wrong, it fixes the problem on the next try, except for one stubborn misreading."""

from __future__ import annotations

import json
import random

from playbook import llm

from .invoices import make


def model(strict: bool = False, seed: int = 9) -> llm.FakeLLM:
    by_text = {x["text"]: x for x in make()}
    habits = {}

    def respond(msgs):
        user = next(m["content"] for m in msgs if m["role"] == "user")
        inv = by_text[user.split("<invoice>\n", 1)[1].rsplit("\n</invoice>", 1)[0]]
        feedback = " ".join(m["content"] for m in msgs[2:] if m["role"] == "user")
        if inv["id"] not in habits:
            rng = random.Random(seed * 1000 + inv["id"])
            habits[inv["id"]] = {h for h, p in [("fence", 0.25), ("chatty", 0.12), ("money_str", 0.12),
                                                ("long_date", 0.1), ("no_due", 0.1), ("invent_po", 0.25),
                                                ("misread_total", 0.12)] if rng.random() < p}
        h = set(habits[inv["id"]])
        data = json.loads(json.dumps(inv["truth"]))
        if "invent_po" in h and data["po_number"] is None and "po_number" not in feedback:
            data["po_number"] = f"PO-{4000 + inv['id'] * 13}"
        if "misread_total" in h and ("total is" not in feedback or inv["id"] % 4 == 0):
            data["total"] = round(data["total"] + 9.0, 2)
        if strict:
            return json.dumps(data)
        if "no_due" in h and "due_date" not in feedback:
            del data["due_date"]
        if "money_str" in h and "number" not in feedback:
            data["total"] = f"${data['total']:,.2f}"
        if "long_date" in h and "date" not in feedback:
            data["invoice_date"] = "Nov 3, 2026"
        text = json.dumps(data, indent=1)
        if "fence" in h and not feedback:
            text = "```json\n" + text + "\n```"
        if "chatty" in h and not feedback:
            text = "Here is the extracted invoice:\n" + text
        return text
    return llm.FakeLLM(respond)
