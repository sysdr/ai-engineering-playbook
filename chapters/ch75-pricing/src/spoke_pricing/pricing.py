"""Four ways to charge 40 pilot shops, judged on margin and on what each shop gets back."""

from __future__ import annotations

SHOPS = [round(40 * 1.13 ** i) for i in range(40)]   # conversations a month, smallest to largest
COST_PER_CONV = 0.03      # model, retrieval and hosting (Ch. 42)
COST_PER_SHOP = 12.0      # onboarding and support, a month
VALUE_PER_CONV = 2.15     # staff time saved, net of errors (Ch. 72: $559 over 260 requests)
RESOLVED = 0.85           # share of conversations the shop accepts without redoing


def seats(conv: int) -> int:
    return min(4, 1 + conv // 800)


# --8<-- [start:plans]
PLANS = {
    "flat $99": lambda conv: 99.0,
    "per seat $39": lambda conv: 39.0 * seats(conv),
    "per resolved $0.40": lambda conv: 0.40 * conv * RESOLVED,                    # (1)
    "base + usage": lambda conv: 49.0 + 0.30 * max(0, conv * RESOLVED - 150),     # (2)
}


def judge(plan) -> dict:
    rev = cost = 0.0
    losing = overpaying = 0
    for conv in SHOPS:
        price, c = plan(conv), conv * COST_PER_CONV + COST_PER_SHOP
        rev, cost = rev + price, cost + c
        losing += price < c                                                       # (3)
        overpaying += price > 0.5 * conv * VALUE_PER_CONV                         # (4)
    return {"revenue": rev, "margin": (rev - cost) / rev, "losing": losing,
            "overpaying": overpaying}
# --8<-- [end:plans]
