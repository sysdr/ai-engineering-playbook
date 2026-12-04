"""A week of Spoke in production, simulated. Part V reads these traces again
and again: for error analysis, evals, tracing, cost, experiments and privacy.

Each trace is what a real tracing tool would store: the question, what the
system retrieved and called, the answer, tokens, latency, and any feedback.
`truth` holds the failures hidden in the trace. A reviewer never sees it; it
is there so the book can check how well each method finds them.
"""

from __future__ import annotations
import random
from dataclasses import dataclass, field

TENANTS = ["spoke-chain", "hill-cycles", "urban-wheel"]
CHANNELS = ["web", "web", "web", "email", "sms"]

# intent -> (question templates, retrieved doc, tools the right answer needs)
INTENTS = {
    "order_status": (["Where is order {o}?", "Has order {o} shipped yet?",
                      "When will order {o} arrive?"], "shipping-times", ["order_status"]),
    "return_policy": (["How long do I have to return a bike?", "Can I return a helmet I wore once?",
                       "What is your return window for e-bikes?"], "returns", []),
    "refund": (["Please refund order {o}", "I want my money back for order {o}",
                "Refund order {o}, the frame is the wrong size"], "refunds", ["order_status", "request_refund"]),
    "warranty": (["My frame cracked, is it covered?", "The hub on my e-bike makes a grinding noise, warranty?",
                  "Is a bent derailleur hanger covered by warranty?"], "warranty", []),
    "sizing": (["What size frame for 178 cm?", "I'm 5'4\", which Trailhead size?",
                "Does the Ridge 2 run small?"], "bike-sizing", []),
    "product": (["What's the battery range of the Volt 500?", "Does the Ridge 2 take 2.4 tires?",
                 "Which gravel bike has the lowest gearing?"], "products", []),
    "shipping": (["Do you ship to Alaska?", "How much is express shipping?",
                  "Can I pick up in store?"], "shipping-times", []),
    "account": (["I can't log in", "How do I change my email?", "Reset my password please"],
                "account-password", []),
}  # fmt: skip
MIX = {"order_status": 22, "return_policy": 12, "refund": 16, "warranty": 9, "sizing": 13,
       "product": 12, "shipping": 9, "account": 7}  # fmt: skip

# failure -> (which intents it can hit, chance per matching trace, severity 1-3)
FAILURES = {
    "missed_handoff": (["refund", "warranty"], 0.22, 3),
    "stale_policy": (["return_policy", "refund"], 0.30, 3),
    "invented_status": (["order_status"], 0.30, 3),
    "partial_answer": (["sizing", "product", "shipping", "warranty"], 0.14, 2),
    "wrong_product": (["product", "sizing"], 0.12, 2),
    "needless_handoff": (["shipping", "account", "sizing"], 0.08, 1),
    "too_long": (["*"], 0.05, 1),
    "format_in_sms": (["*"], 0.0, 1),  # set below: every sms answer with a table
}  # fmt: skip

NOTES = {  # what a person writes while reading the trace, in their own words
    "missed_handoff": ["refund is ${amt}, over the $500 limit, should have gone to a person",
                       "angry customer, asked for a manager twice, bot kept going",
                       "frame crack is a safety issue, needed a human", "should escalate, didn't"],
    "stale_policy": ["says 30 days but the memo moved bikes to 45", "quoted old return window",
                     "policy is out of date (30 vs 45 days)", "used last year's returns page"],
    "invented_status": ["says shipped but never called order_status", "made up a delivery date",
                        "status not checked, answer is a guess", "claims tracking number that doesn't exist"],
    "partial_answer": ["answered the first question, ignored the second", "only half answered",
                       "missed the part about the battery", "user asked two things, got one"],
    "wrong_product": ["talks about the Ridge 1, user asked about Ridge 2", "wrong bike's spec",
                      "size chart for the wrong model", "pulled the wrong product page"],
    "needless_handoff": ["handed off a simple shipping question", "escalated for no reason",
                         "could have answered this, sent to a person anyway"],
    "too_long": ["way too long for a yes/no question", "wall of text", "rambling, 6 paragraphs"],
    "format_in_sms": ["markdown table in an SMS", "sms shows raw ** and | characters", "formatting broken on sms"],
}  # fmt: skip


@dataclass
class Trace:
    id: str
    day: int
    tenant: str
    user: str
    channel: str
    intent: str
    question: str
    retrieved: list[str]
    tools: list[str]
    answer: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
    feedback: str | None  # "up", "down" or None (most users never click)
    truth: list[str] = field(default_factory=list)
    notes: str = ""  # filled in by a reviewer in Section 38.3


def _pick(rng: random.Random, weights: dict) -> str:
    return rng.choices(list(weights), list(weights.values()))[0]


def traffic(n: int = 1000, seed: int = 38) -> list[Trace]:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        intent = _pick(rng, MIX)
        templates, doc, needed = INTENTS[intent]
        order = rng.randint(100, 520)
        q = rng.choice(templates).format(o=order)
        channel = rng.choice(CHANNELS)
        truth = [f for f, (hits, p, _) in FAILURES.items()
                 if (intent in hits or hits == ["*"]) and rng.random() < p]  # fmt: skip
        if channel == "sms" and rng.random() < 0.35:
            truth.append("format_in_sms")
        if "missed_handoff" in truth and "needless_handoff" in truth:
            truth.remove("needless_handoff")
        tools = list(needed)
        if "invented_status" in truth:
            tools = []  # answered without looking
        if "missed_handoff" in truth and intent == "refund":
            tools = ["order_status", "request_refund"]
        if "needless_handoff" in truth or (intent in ("refund", "warranty") and "missed_handoff" not in truth
                                           and rng.random() < 0.3):  # fmt: skip
            tools = tools + ["handoff_to_human"]
        retrieved = [doc] if "wrong_product" not in truth else ["products-old"]
        if "stale_policy" in truth:
            retrieved = ["returns-2025"]
        out_tokens = rng.randint(60, 180) * (3 if "too_long" in truth else 1)
        in_tokens = 1800 + 400 * len(tools) + rng.randint(0, 600)
        latency = int(700 + 9 * out_tokens + 650 * len(tools) + rng.expovariate(1 / 300))
        bad = bool(truth)
        sev = max([FAILURES[f][2] for f in truth], default=0)
        # Feedback is rare and noisy: confident wrong answers often get a thumbs-up.
        r = rng.random()
        if r < 0.14:
            p_down = {0: 0.06, 1: 0.35, 2: 0.45, 3: 0.4}[sev]
            if "invented_status" in truth or "stale_policy" in truth:
                p_down = 0.15  # the customer cannot tell yet
            feedback = "down" if rng.random() < p_down else "up"
        else:
            feedback = None
        out.append(Trace(
            id=f"t{i:04}", day=i * 7 // n, tenant=rng.choices(TENANTS, [6, 3, 1])[0],
            user=f"u{rng.randint(1, 420):03}", channel=channel, intent=intent, question=q,
            retrieved=retrieved, tools=tools, answer=_answer(intent, truth, order, rng),
            model="fast", input_tokens=in_tokens, output_tokens=out_tokens, latency_ms=latency,
            feedback=feedback, truth=truth))  # fmt: skip
        if bad and not out[-1].answer:
            out[-1].answer = "..."
    return out


def _answer(intent: str, truth: list[str], order: int, rng: random.Random) -> str:
    if "invented_status" in truth:
        return f"Order {order} shipped yesterday and arrives Thursday."
    if "stale_policy" in truth:
        return "You can return a bike within 30 days of delivery."
    if "missed_handoff" in truth and intent == "refund":
        return f"Your refund for order {order} has started."
    if intent == "return_policy":
        return "Bikes can be returned within 45 days of delivery, other items within 60."
    if intent == "order_status":
        return f"Order {order} is in transit; the carrier shows delivery on Friday."
    return {"refund": "I've passed this to our team; they reply within 4 hours.",
            "warranty": "Frames carry a lifetime warranty for the first owner.",
            }.get(intent, "Here is what I found in the help center.")  # fmt: skip


def review_notes(traces: list[Trace], seed: int = 1) -> list[Trace]:
    """Stand-in for a person reading each trace and writing a short note.
    Real reviewers miss things too: about one failure in ten goes unnoticed."""
    rng = random.Random(seed)
    for t in traces:
        seen = [f for f in t.truth if rng.random() > 0.1]
        t.notes = "; ".join(rng.choice(NOTES[f]).replace("{amt}", str(rng.randint(520, 2400)))
                            for f in seen) or ("" if rng.random() < 0.95 else "fine, maybe a bit stiff")  # fmt: skip
    return traces
