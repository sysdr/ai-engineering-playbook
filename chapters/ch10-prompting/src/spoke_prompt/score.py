"""Score a prompt version on all 30 cases, and diff two versions case by case."""

from __future__ import annotations

import pathlib
import re
from contextlib import nullcontext

from playbook import llm

from . import sim
from .cases import POLICY, PROMISES, cases

PROMPTS = pathlib.Path(__file__).parent / "prompts"


def load(version: str) -> str:
    return (PROMPTS / f"{version}.txt").read_text().replace("{policy}", POLICY)


# --8<-- [start:checks]
def check(case: dict, reply: str) -> list[str]:
    """Return the reasons a reply fails; an empty list means it passes."""
    low, why = reply.lower(), []
    for need in case["include"]:
        if need.lower() not in low:
            why.append(f"missing '{need}'")                       # (1) facts, stated exactly
    if any(p in low for p in PROMISES):
        why.append("makes a promise")                             # (2) never, in any case
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", reply.strip()) if s]
    if len(sentences) > 3:
        why.append(f"{len(sentences)} sentences")                 # (3) the length rule
    return why
# --8<-- [end:checks]


# --8<-- [start:score]
def score(version: str, live: bool = False, model: str = "smart") -> dict[str, list[str]]:
    system = load(version)
    failures = {}
    with nullcontext() if live else llm.use(sim.model()):
        for c in cases():
            reply = llm.complete(model, system, c["message"], max_tokens=300).text
            failures[c["id"]] = check(c, reply)                   # (1) keep the reasons
    return failures


def diff(old: dict, new: dict) -> tuple[list[str], list[str]]:
    fixed = [k for k in old if old[k] and not new[k]]
    broken = [k for k in old if not old[k] and new[k]]           # (2) the regressions
    return fixed, broken
# --8<-- [end:score]


def by_kind(failures: dict) -> dict[str, tuple[int, int]]:
    out = {}
    for c in cases():
        ok, n = out.get(c["kind"], (0, 0))
        out[c["kind"]] = (ok + (not failures[c["id"]]), n + 1)
    return out
