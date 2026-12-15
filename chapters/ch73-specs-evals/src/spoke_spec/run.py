"""Run a prompt version against the spec and report by requirement."""

from __future__ import annotations

import pathlib
from contextlib import nullcontext

from playbook import llm

from . import sim
from .spec import SPEC, check

PROMPTS = pathlib.Path(__file__).resolve().parents[2] / "prompts"


def run(version: str, live: bool = False, model: str = "smart") -> dict[str, tuple[int, int]]:
    system = (PROMPTS / f"{version}.txt").read_text()
    out = {}
    with nullcontext() if live else llm.use(sim.model()):
        for r in SPEC:
            ok = sum(not check(c, llm.complete(model, system, c.message).text) for c in r.cases)
            out[r.id] = (ok, len(r.cases))
    return out
