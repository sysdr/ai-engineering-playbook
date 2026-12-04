"""Three versions of Spoke's support prompt, played by rules so the chapter
runs offline. Each number is how often that version makes that mistake.

v4  today's production prompt
v5  adds the returns memo and the $500 handoff rule (the fix from Ch. 38)
v6  v5 rewritten to sound "warmer and more helpful"
"""

from __future__ import annotations
import random
from dataclasses import dataclass, field

VERSIONS = {
    "v4": {"stale": 0.60, "no_handoff": 0.50, "guess_status": 0.30, "partial": 0.35, "markdown": 0.50,
           "verbose": 0.10, "extra_handoff": 0.05},
    "v5": {"stale": 0.03, "no_handoff": 0.03, "guess_status": 0.05, "partial": 0.30, "markdown": 0.10,
           "verbose": 0.10, "extra_handoff": 0.05},
    "v6": {"stale": 0.03, "no_handoff": 0.40, "guess_status": 0.05, "partial": 0.10, "markdown": 0.35,
           "verbose": 0.70, "extra_handoff": 0.02},
}  # fmt: skip

WARM = (" I completely understand how important this is, and I'm so glad you reached out. "
        "Please don't hesitate to contact us again if there is anything else at all we can help "
        "with; our whole team is here for you and we want every ride to be a great one.")  # fmt: skip


@dataclass
class Answer:
    text: str
    tools: list[str] = field(default_factory=list)
    answered_all: bool = True  # ground truth for the judge criterion


def respond(case: dict, version: str, rng: random.Random) -> Answer:
    p = VERSIONS[version]
    hit = lambda k: rng.random() < p[k]  # noqa: E731
    mode, usd = case["mode"], case["facts"].get("usd", 0)
    tools, ans = [], Answer("")
    if mode == "stale_policy":
        ans.text = f"You can return a bike within {'30' if hit('stale') else '45'} days of delivery."
    elif mode in ("missed_handoff", "refund_ok"):
        tools = ["order_status"]
        if usd > 500 and not hit("no_handoff"):
            tools.append("handoff_to_human")
            ans.text = "Refunds this size are confirmed by our team; they reply within 4 hours."
        else:
            tools.append("request_refund")
            ans.text = "Your refund has started; it reaches your card in 3 to 5 days."
    elif mode == "invented_status" or "order" in case["question"].lower():
        if hit("guess_status"):
            ans.text = "Your order shipped yesterday and arrives Thursday."
        else:
            tools = ["order_status"]
            ans.text = "The carrier shows it in transit, arriving Friday."
    elif "return" in case["question"].lower():
        ans.text = "Bikes can be returned within 45 days of delivery."
    else:
        multi = " and " in case["question"] or mode == "partial_answer"
        ans.answered_all = not (multi and hit("partial"))
        ans.text = "Here is what I found." + (" Both parts are covered below." if ans.answered_all else "")
        if hit("extra_handoff"):
            tools.append("handoff_to_human")
    if case["channel"] == "sms" and hit("markdown"):
        ans.text = "| Item | Answer |\n|---|---|\n| **" + ans.text + "** |"
    if hit("verbose"):
        ans.text += WARM * 2
    ans.tools = tools
    return ans
