"""Local models on Chapter 9's cases, and when running locally pays for itself."""

from __future__ import annotations

from spoke_choose import compare, sims
from spoke_choose.cases import all_cases

# Simulated quantized local models on a laptop-class GPU or Apple silicon. Marginal price: zero.
LOCAL = [sims.Profile("local-8b-q4", "local", 0.0, 0.0, 0.25, 45,
                      {"triage": 0.60, "reply": 0.45, "refund": 0.30}, {}),
         sims.Profile("local-14b-q4", "local", 0.0, 0.0, 0.35, 25,
                      {"triage": 0.70, "reply": 0.55, "refund": 0.35}, {})]


def triage_table() -> dict:
    cases = [c for c in all_cases() if c["task"] == "triage"]
    rows = []
    for p in [sims.PROFILES[0]] + LOCAL:
        rows += compare.run(p, cases)
    return compare.summarize(rows)["triage"]


# --8<-- [start:breakeven]
def breakeven(hardware_per_month: float, price_in: float, price_out: float,
              in_per_task: int, out_per_task: int) -> float:
    """Tasks per month at which the API bill equals the cost of running your own box."""
    api_per_task = (in_per_task * price_in + out_per_task * price_out) / 1e6
    return hardware_per_month / api_per_task
# --8<-- [end:breakeven]
