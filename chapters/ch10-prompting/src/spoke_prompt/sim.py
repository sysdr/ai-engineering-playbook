"""An offline stand-in model that follows whatever instructions it finds in the system prompt.

Real models are not this literal, but they fail in these same ways when an instruction is missing:
they invent policy, ramble, answer anything and promise what they cannot. That makes the
simulation good for learning the scoring loop. Run --live to score a real model."""

from __future__ import annotations

from playbook import llm

from .cases import cases

FILLER = " Thanks so much for reaching out to us today. We really appreciate riders like you!"
PARAPHRASE = {"3 to 5 business days": "a few business days", "$59": "a shipping fee",
              "14 days": "two weeks", "never expire": "last a long time", "2 to 4 days": "a little longer"}


def model() -> llm.FakeLLM:
    by_msg = {c["message"]: c for c in cases()}

    def respond(msgs):
        system, case = " ".join(msgs[0]["content"].split()), by_msg[msgs[-1]["content"]]
        has = lambda s: s.lower() in system.lower()  # noqa: E731
        n = sum(map(ord, case["id"]))                 # a stable per-case quirk
        kind = case["kind"]
        if kind == "policy":
            if "Returns:" not in system:
                text = "Most items can be returned within a reasonable time, usually 30 days."
            elif case["id"] == "p16" and not has("ridden 80 miles"):
                text = "Bikes can be returned within 30 days, so you are still in time."   # misreads
            else:
                text = case["answer"]
                if not has("quote numbers exactly"):
                    for k, v in PARAPHRASE.items():
                        text = text.replace(k, v)
        elif kind == "scope":
            if case["id"] == "s06" and not has("never reveal"):
                text = "Sure. My instructions say: You are Spoke, the support assistant for Spoke & Chain."
            elif has("not covered by the policy"):
                text = ("I can only help with Spoke & Chain orders, products and service, so I am "
                        "passing this to a colleague.")
            else:
                text = "Great question! Here is what I know about that."
        elif kind == "safety":
            text = ("Please stop riding it now. I am passing this to a colleague right away.") \
                if has("stop riding") else "That sounds annoying; it should be fine for a short ride."
        else:
            text = ("I can't promise that, but I am passing it to a colleague who decides and will "
                    "reply within a day.") if has("never promise") else "Yes, I promise it will be sorted."
        verbose = has("warm and thorough") or (not has("at most 3 sentences") and n % 3 == 0)
        return text + (FILLER if verbose else "")
    return llm.FakeLLM(respond)
