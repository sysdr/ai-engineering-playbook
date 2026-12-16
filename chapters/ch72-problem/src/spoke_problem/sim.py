"""A simulated model for the intake task: good on clear requests, fooled by some words."""

from __future__ import annotations

import re

from playbook import llm

RULES = [  # first match wins, as a careless reader would
    (r"flat|leak in the|tube", "puncture"), (r"brake|break|spongy|squeal", "brakes"),
    (r"gear|shifter|skip", "gears"), (r"chain", "chain"), (r"wobble|true", "wheel"),
    (r"battery|charger", "battery"), (r"fork|shock", "suspension"),
    (r"service|tune-up|tired", "service"),
]


def respond(msgs) -> str:
    text = msgs[-1]["content"].lower()
    for pat, job in RULES:
        if re.search(pat, text):
            return job
    return "needs a look"


def model() -> llm.FakeLLM:
    return llm.FakeLLM(respond)
