"""Back-of-envelope sizing for an LLM system: traffic, tokens and monthly model cost."""

from __future__ import annotations

from dataclasses import dataclass

PRICE = {"small": (0.10, 0.50), "large": (2.00, 10.00)}   # $ per 1M tokens in, out (Dec 2026)


@dataclass
class Load:
    users: int = 1_000_000
    conv_per_user_month: float = 0.3
    turns_per_conv: float = 4
    tokens_in: int = 3_000          # prompt + retrieved articles + history, per turn
    tokens_out: int = 250
    peak_factor: float = 3.0
    small_share: float = 0.7
    cached_share: float = 0.5       # input tokens served from the prompt cache


# --8<-- [start:size]
def size(load: Load) -> dict[str, float]:
    turns = load.users * load.conv_per_user_month * load.turns_per_conv      # a month
    peak_rps = turns / (30 * 86_400) * load.peak_factor                      # (1)
    cost = 0.0
    for model, share in (("small", load.small_share), ("large", 1 - load.small_share)):
        p_in, p_out = PRICE[model]
        fresh = load.tokens_in * (1 - load.cached_share)
        cached = load.tokens_in * load.cached_share * 0.1                     # (2)
        per_turn = ((fresh + cached) * p_in + load.tokens_out * p_out) / 1e6
        cost += turns * share * per_turn
    naive = turns * (load.tokens_in * 2.00 + load.tokens_out * 10.00) / 1e6  # (3)
    return {
        "conversations": load.users * load.conv_per_user_month,
        "turns": turns,
        "peak_rps": peak_rps,
        "tokens_per_s_peak": peak_rps * (load.tokens_in + load.tokens_out),
        "cost_month": cost,
        "naive_cost_month": naive,
        "cost_per_conv": cost / (load.users * load.conv_per_user_month),
    }
# --8<-- [end:size]
