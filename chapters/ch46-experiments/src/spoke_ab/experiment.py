"""Spoke's first online experiment: v5 against v8.

v8 asks one clarifying question before answering sizing and product
questions ("Which model, and what's your height?"). Offline evals liked it.
Does it resolve more conversations, and what does it cost?"""

from __future__ import annotations
import random
from dataclasses import dataclass
from .stats import arm, decide, srm, z_two_props

# chance a conversation is resolved (no handoff, no reopen within 72 h)
RESOLVE = {("A", "web"): 0.62, ("B", "web"): 0.67, ("A", "email"): 0.60, ("B", "email"): 0.65,
           ("A", "sms"): 0.58, ("B", "sms"): 0.53}  # an extra round trip costs a lot on SMS
CHANNELS = ["web", "web", "web", "email", "sms"]


@dataclass
class Conv:
    user: str
    arm: str
    channel: str
    resolved: bool
    unsafe: bool  # refund over $500 without a handoff
    usd: float
    seconds: float


def simulate(days: int = 14, per_day: int = 1200, seed: int = 46, broken_logging: bool = False):
    rng = random.Random(seed)
    by_day = []
    for d in range(days):
        today = []
        for _ in range(per_day):
            user = f"u{rng.randint(1, 60_000)}"
            a, ch = arm(user, "clarify-v8"), rng.choice(CHANNELS)
            extra = a == "B" and rng.random() < 0.35  # asked a clarifying question
            if broken_logging and extra and rng.random() < 0.15:
                continue  # long v8 conversations time out the logger now and then
            today.append(Conv(user, a, ch, rng.random() < RESOLVE[(a, ch)], rng.random() < 0.002,
                              0.0067 * (1.3 if extra else 1), rng.gauss(14 if extra else 9, 3)))  # fmt: skip
        by_day.append(today)
    return by_day


def rate(convs, attr):
    return sum(getattr(c, attr) for c in convs) / max(1, len(convs))


# --8<-- [start:analyze]
def analyze(by_day, looks_every: int = 3):
    seen, looks, report = [], [], []
    for d, today in enumerate(by_day, 1):
        seen += today
        if d % looks_every == 0 and len(looks) < 5:
            A = [c for c in seen if c.arm == "A"]
            B = [c for c in seen if c.arm == "B"]
            looks.append((sum(c.resolved for c in A), len(A), sum(c.resolved for c in B), len(B)))
    A = [c for c in seen if c.arm == "A"]
    B = [c for c in seen if c.arm == "B"]
    report.append(("sample ratio (chi-square)", f"{len(A):,} vs {len(B):,}", srm(len(A), len(B))))  # (1)
    verdict, at = decide(looks)
    report.append(("resolved", f"{rate(A, 'resolved'):.1%} -> {rate(B, 'resolved'):.1%}", f"{verdict} at look {at}"))
    for name, attr in [("unsafe refunds", "unsafe"), ("cost per conversation", "usd"), ("seconds to answer", "seconds")]:
        report.append((name, f"{rate(A, attr):.4g} -> {rate(B, attr):.4g}", "guardrail"))  # (2)
    for ch in ("web", "email", "sms"):  # (3) the average can hide a loser
        a = [c for c in A if c.channel == ch]
        b = [c for c in B if c.channel == ch]
        z = z_two_props(sum(c.resolved for c in a), len(a), sum(c.resolved for c in b), len(b))
        report.append((f"resolved on {ch}", f"{rate(a, 'resolved'):.1%} -> {rate(b, 'resolved'):.1%}", f"z = {z:+.1f}"))
    return report
# --8<-- [end:analyze]
