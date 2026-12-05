"""Who costs what: attribute every token to a tenant, then share the rest."""

from __future__ import annotations
import collections
from spoke_errors.traffic import traffic

PRICE = {"fast": (0.10, 0.50), "smart": (2.00, 10.00)}  # USD per 1M tokens, Dec 2026
HARD = {"refund", "warranty", "sizing", "product"}  # routed to smart (Chapter 42)
PLAN_USD = {"spoke-chain": 400.0, "hill-cycles": 250.0, "urban-wheel": 150.0}  # per month
SHARED_USD = 180.0  # per month: evals, embeddings, tracing, the on-call budget


# --8<-- [start:attribute]
def attribute(traces, scale: float = 120.0) -> list[tuple]:
    """Direct cost from each trace's tokens; shared cost split by usage.
    `scale` turns the 1,000-conversation sample into a month (120,000)."""
    direct = collections.Counter()
    for t in traces:
        pin, pout = PRICE["smart" if t.intent in HARD else "fast"]
        direct[t.tenant] += (t.input_tokens * pin + t.output_tokens * pout) / 1e6 * scale
    total = sum(direct.values())
    rows = []
    for tenant, usd in direct.most_common():
        shared = SHARED_USD * usd / total  # (1) by usage, not split evenly
        cost = usd + shared
        plan = PLAN_USD[tenant]
        rows.append((tenant, usd, shared, cost, plan, 1 - cost / plan))
    return rows
# --8<-- [end:attribute]


def month():
    return attribute(traffic())
