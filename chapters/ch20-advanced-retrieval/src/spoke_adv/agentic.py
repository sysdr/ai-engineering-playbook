"""Agentic retrieval: the model decides if it has enough, or what to search next."""
from __future__ import annotations
import json
from playbook import llm

# --8<-- [start:agentic]
JUDGE = """You are gathering help-center passages to answer a customer.
Given the question and the passages so far, reply with JSON:
{"enough": true} if the passages answer every part of the question, or
{"enough": false, "next_query": "..."} naming what is still missing."""


def agentic_retrieve(question, retriever, groups, max_steps: int = 3, model: str = "fast"):
    found, query, steps = {}, question, []
    for _ in range(max_steps):                                    # (1) a hard step budget
        for c in retriever.retrieve(query, groups, k=5)[0]:
            found.setdefault(c.id, c)
        steps.append(query)
        passages = "\n\n".join(c.text for c in list(found.values())[:12])
        reply = llm.complete(model, JUDGE, f"Question: {question}\n\nPassages:\n{passages}", max_tokens=80).text
        try:
            verdict = json.loads(reply)
        except json.JSONDecodeError:
            break                                                 # (2) unreadable = stop, answer with what we have
        if verdict.get("enough") or not verdict.get("next_query"):
            break
        query = verdict["next_query"]
    return list(found.values()), steps
# --8<-- [end:agentic]
