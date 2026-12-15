"""Score a design answer the way a calibrated interviewer would: present, then specific."""

from __future__ import annotations

import re

SECTION = re.compile(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", re.M | re.S)

# --8<-- [start:rubric]
RUBRIC = {                        # section -> words that show it was really covered
    "requirements": r"users|latency|scope|must",
    "sizing": r"per second|tokens|qps|rps|a month",
    "architecture": r"router|retriev|tool|gateway|queue",
    "data": r"index|chunk|store|database|fresh",
    "evals": r"eval|golden|offline|online|a/b",
    "failure modes": r"fallback|timeout|retry|degrade|outage",
    "cost": r"\$|cost|cache|routing",
    "safety": r"injection|approval|guardrail|permission|pii",
    "tradeoffs": r"instead|because|tradeoff|chose",
}


def score(answer: str) -> dict[str, int]:
    sections = {m.group(1).strip().lower(): m.group(2)
                for m in SECTION.finditer(answer)}                            # (1)
    out = {}
    for name, words in RUBRIC.items():
        body = sections.get(name, "")
        covered = bool(re.search(words, body, re.I))
        specific = covered and bool(re.search(r"\d", body))                   # (2)
        out[name] = covered + specific                                        # (3)
    return out
# --8<-- [end:rubric]


def total(scores: dict[str, int]) -> tuple[int, int]:
    return sum(scores.values()), 2 * len(scores)
