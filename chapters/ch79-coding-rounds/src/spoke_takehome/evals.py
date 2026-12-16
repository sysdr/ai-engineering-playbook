"""Score the service on the 60 Spoke questions: retrieval, citations and abstention."""

from __future__ import annotations

import json
import pathlib

from playbook import llm

from .index import BM25, load
from .service import answer, offline

QUESTIONS = pathlib.Path(__file__).resolve().parents[4] / "data" / "spoke" / "evals" / "questions.jsonl"


def questions() -> list[dict]:
    return [json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]


# --8<-- [start:eval]
def evaluate(threshold: float = 5.0, stemming: bool = True) -> dict[str, float]:
    docs = load()
    index = BM25(docs, stemming=stemming)
    inside = {"n": 0, "hit3": 0, "cited_right": 0, "abstained": 0}
    outside = {"n": 0, "abstained": 0}
    with llm.use(offline()):
        for q in questions():
            a = answer(q["question"], index, docs, threshold)
            if q["type"] == "out-of-scope":
                outside["n"] += 1
                outside["abstained"] += a.abstained                          # (1)
                continue
            inside["n"] += 1
            inside["hit3"] += any(g in a.retrieved for g in q["gold"])       # (2)
            inside["abstained"] += a.abstained
            inside["cited_right"] += bool(set(a.citations) & set(q["gold"]))  # (3)
    return {
        "hit@3": inside["hit3"] / inside["n"],
        "cited right": inside["cited_right"] / inside["n"],
        "wrongly abstained": inside["abstained"] / inside["n"],
        "abstained out of scope": outside["abstained"] / outside["n"],
    }
# --8<-- [end:eval]
