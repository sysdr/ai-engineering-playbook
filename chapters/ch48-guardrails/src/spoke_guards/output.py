"""Output guards on a week of Spoke traces (Ch. 38). The trick is to check
claims against something you already know, not to ask a second model
whether the answer "seems fine"."""

from __future__ import annotations
import re
from spoke_errors.traffic import traffic

POLICY = {"returns": {"45", "60"}, "refunds": {"45", "60"}}  # the current returns memo
STATUS = re.compile(r"\b(shipped|in transit|arrives?|delivered)\b", re.I)


# --8<-- [start:output]
def check(trace) -> list[str]:
    problems = []
    days = set(re.findall(r"(\d+) days", trace.answer))
    current = set().union(*(POLICY.get(d, set()) for d in trace.retrieved))
    if days and not days <= current:  # (1) a number the current policy doesn't contain
        problems.append("policy number not in current policy")
    if STATUS.search(trace.answer) and "order_status" not in trace.tools:
        problems.append("order status without a lookup")  # (2) a claim with no source
    if trace.channel == "sms" and re.search(r"\||\*\*|^#", trace.answer, re.M):
        problems.append("markdown in an SMS")  # (3) repair it, don't block
    return problems
# --8<-- [end:output]


def evaluate(n: int = 1000, seed: int = 38):
    targets = {"policy number not in current policy": "stale_policy",
               "order status without a lookup": "invented_status"}  # fmt: skip
    out = {}
    ts = traffic(n=n, seed=seed)
    for problem, mode in targets.items():
        flagged = [problem in check(t) for t in ts]
        has = [mode in t.truth for t in ts]
        tp = sum(f and h for f, h in zip(flagged, has))
        fp = sum(f and not h for f, h in zip(flagged, has))
        out[mode] = (tp, sum(has), fp, len(ts) - sum(has))
    return out
