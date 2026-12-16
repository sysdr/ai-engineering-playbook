"""Offline stand-ins for three model tiers, so the lab runs free and gives the same numbers every time.

Each profile carries December 2026 list prices and a latency shape. A simulated model answers a case
correctly when the case's difficulty is below its skill for that task; otherwise it gives the kind of
wrong answer real models give. Replace these with your own measurements by running with --live."""

from __future__ import annotations

from dataclasses import dataclass

from playbook import llm

from .cases import all_cases


@dataclass(frozen=True)
class Profile:
    name: str
    model: str            # what --live sends to playbook.llm
    price_in: float       # USD per million input tokens
    price_out: float      # USD per million output tokens
    ttft: float           # seconds to first token
    tps: float            # output tokens per second
    skill: dict           # task -> difficulty it can handle
    think: dict           # task -> hidden reasoning tokens it spends


PROFILES = [
    Profile("haiku-5.5", "anthropic/claude-haiku-5-5", 0.10, 0.50, 0.35, 190,
            {"triage": 0.70, "reply": 0.50, "refund": 0.35}, {}),
    Profile("sonnet-5.5", "anthropic/claude-sonnet-5-5", 2.00, 10.00, 0.70, 95,
            {"triage": 0.85, "reply": 0.80, "refund": 0.62}, {}),
    Profile("opus-5.5", "anthropic/claude-opus-5-5", 4.00, 20.00, 1.10, 60,
            {"triage": 0.85, "reply": 0.80, "refund": 0.95}, {"refund": 900}),
]

WRONG = {"triage": "product_question", "reply": "Please contact support for details on that.",
         "refund": "The refund is the full price.\nREFUND: {full}"}
RIGHT = {"reply": "Under our policy: {keys}. Let me know if you need anything else."}


def tokens(text: str) -> int:
    return max(1, round(len(text) / 4))          # rough English estimate; use the provider's counter live


def fake(profile: Profile) -> llm.FakeLLM:
    by_input = {c["input"]: c for c in all_cases()}

    def respond(msgs):
        case = by_input[msgs[-1]["content"]]
        task, exp = case["task"], case["expect"]
        ok = case["difficulty"] < profile.skill[task]
        if task == "triage":
            text = exp if ok else WRONG["triage"]
        elif task == "reply":
            text = RIGHT["reply"].format(keys="; ".join(exp)) if ok else WRONG["reply"]
        else:
            full = case["input"].split("$")[1].split()[0].rstrip(",.")
            text = f"Working through the policy.\nREFUND: {exp:.2f}" if ok else WRONG["refund"].format(full=full)
        prompt = "".join(str(m["content"]) for m in msgs)
        return llm.Reply(text, tokens(prompt), tokens(text) + profile.think.get(task, 0))
    return llm.FakeLLM(respond)
