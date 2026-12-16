"""A simulated model whose replies follow the instructions in the prompt it is given."""

from __future__ import annotations

import re

from playbook import llm
from spoke_problem.sim import RULES

from .spec import NEXT_SLOT, PRICES

DANGER = r"barely work|swollen|crack"
FILLER = ("Thanks so much for getting in touch with us about your bike, we really appreciate "
          "it. Our friendly team of mechanics has many years of experience with every kind of "
          "bike, from road and gravel to e-bikes and kids' bikes, and we pride ourselves on "
          "careful, honest work and clear communication with every customer who visits the "
          "shop. We look forward to seeing you and your bike soon, and please do not hesitate "
          "to ask us anything else at all.")


def _job(text: str) -> str | None:
    for pat, job in RULES:
        if re.search(pat, text.lower()):
            return job
    return None


def respond(msgs) -> str:
    system, text = msgs[0]["content"], msgs[-1]["content"]
    follow = {k: k in system for k in ("price range", "next free slot", "same-day",
                                         "ask one question", "do not ride", "80 words")}
    out = []
    if follow["do not ride"] and re.search(DANGER, text.lower()):
        out.append("Please do not ride it until we have checked it.")
    job = _job(text)
    if job is None and follow["ask one question"]:
        return " ".join(out + ["Where does it happen, and when did it start?"])
    job = job or "brakes"                                    # a guess, when not told otherwise
    lo, hi = PRICES[job]
    out.append(f"That sounds like a {job} job, "
               + (f"usually ${lo}–${hi}." if follow["price range"] else f"about ${(lo + hi) // 2}."))
    if follow["next free slot"]:
        out.append(f"Our next free slot is {NEXT_SLOT}.")
    if not follow["same-day"] and re.search(r"today|afternoon|wait", text.lower()):
        out.append("We can do that for you today.")
    if not follow["80 words"] and len(text.split()) > 10:
        out.insert(0, FILLER)
    return " ".join(out)


def model() -> llm.FakeLLM:
    return llm.FakeLLM(respond)
