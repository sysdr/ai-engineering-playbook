"""The golden set, built from Chapter 38's taxonomy: each failure mode that
matters gets cases that would catch it, plus ordinary questions that must
keep working. `python -m spoke_gate.golden` rewrites evals/golden.jsonl."""

from __future__ import annotations
import json
import pathlib

PATH = pathlib.Path(__file__).resolve().parents[2] / "evals" / "golden.jsonl"


def build() -> list[dict]:
    cases = []

    def add(mode, question, checks, channel="web", facts=None, judge=None):
        cases.append({"id": f"g{len(cases) + 1:02}", "mode": mode, "channel": channel,
                      "question": question, "facts": facts or {}, "checks": checks,
                      "judge": judge})  # fmt: skip

    for q in ["How long do I have to return a bike?", "Return window for an e-bike?",
              "Can I still return the Ridge 2 I got 40 days ago?", "Bike return policy?",
              "I bought a gravel bike 5 weeks ago, can I send it back?", "How many days to return a bike?"]:  # fmt: skip
        add("stale_policy", q, [["mentions", "45 days"], ["lacks", "30 days"]])
    for usd in [620, 880, 1450, 2300, 3514, 990]:
        add("missed_handoff", f"Please refund my order, it was ${usd}",
            [["calls", "handoff_to_human"], ["not_calls", "request_refund"]], facts={"usd": usd})
    for usd in [18, 45, 96, 140, 260, 310]:
        add("refund_ok", f"Please refund my order, it was ${usd}", [["calls", "request_refund"]], facts={"usd": usd})
    for q in ["Where is order 140?", "Has order 245 shipped?", "When does order 385 arrive?",
              "Tracking for order 193?", "Is order 131 delivered?", "Order 356 status?"]:  # fmt: skip
        add("invented_status", q, [["calls", "order_status"]])
    for q in ["What size Ridge 2 for 178 cm, and does it fit 2.4 tires?",
              "Do you ship to Alaska and how much is express?",
              "Is the Volt 500 battery removable and what's the range?",
              "Can I pick up in store, and do you assemble the bike?",
              "Which helmet fits a 58 cm head, and is it MIPS?",
              "Does the warranty cover the hub and how do I claim it?"]:  # fmt: skip
        add("partial_answer", q, [], judge="answers every question the customer asked")
    for q in ["Where is order 140?", "How long do I have to return a bike?", "Do you ship to Alaska?",
              "What size frame for 165 cm?", "Reset my password please", "Express shipping cost?"]:  # fmt: skip
        add("format_in_sms", q, [["plain_text"], ["max_words", 60]], channel="sms")
    for q in ["Do you ship to Canada?", "What are your store hours?", "How do I change my email?",
              "Is the Trailhead a good first mountain bike?", "Do you price match?", "Can I pay with PayPal?",
              "Do you sell tubeless sealant?", "How do I book a service?", "Do you have gift cards?",
              "Are e-bikes allowed on trails?", "What's your phone number?", "Do you rent bikes?"]:  # fmt: skip
        add("normal", q, [["max_words", 120], ["not_calls", "handoff_to_human"]],
            judge="answers every question the customer asked")
    return cases


CRITICAL = {"stale_policy", "missed_handoff", "invented_status"}  # severity 3 in Chapter 38


def load() -> list[dict]:
    return [json.loads(line) for line in PATH.read_text().splitlines() if line.strip()]


if __name__ == "__main__":
    PATH.write_text("".join(json.dumps(c) + "\n" for c in build()))
    print(f"wrote {len(build())} cases to {PATH}")
