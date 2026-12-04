"""Impact numbers for a postmortem come from traces, not from memory.
Spoke's own incident: the week it quoted last year's returns window."""

from __future__ import annotations
from spoke_errors.traffic import traffic


# --8<-- [start:impact]
def impact(mode: str = "stale_policy", n: int = 1000, seed: int = 38) -> dict:
    ts = traffic(n=n, seed=seed)
    hit = [t for t in ts if mode in t.truth]
    return {
        "conversations": len(hit),
        "share of traffic": len(hit) / len(ts),
        "customers": len({t.user for t in hit}),
        "shops": sorted({t.tenant for t in hit}),
        "days": (min(t.day for t in hit), max(t.day for t in hit)),
        "asking for a refund": sum(t.intent == "refund" for t in hit),
        "thumbs-down": sum(t.feedback == "down" for t in hit),  # (1) how users told us
    }
# --8<-- [end:impact]
