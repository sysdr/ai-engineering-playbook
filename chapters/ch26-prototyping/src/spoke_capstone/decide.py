"""Turn a prototype's results into a decision you can defend."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Bars:
    min_pass_rate: float = 0.80        # share of 20 real examples handled acceptably
    max_cost_usd: float = 0.02         # per task, at expected volume
    max_p95_s: float = 4.0
    max_severe: int = 0                # harmful or policy-breaking outputs


# --8<-- [start:decide]
def decide(pass_rate: float, cost_usd: float, p95_s: float, severe: int,
           ceiling: float, bars: Bars = Bars()) -> tuple[str, list[str]]:
    """ceiling = pass rate with a hand-picked perfect context: the best this
    design could ever do. It separates 'needs work' from 'wrong idea'."""
    reasons = []
    if severe > bars.max_severe:
        reasons.append(f"{severe} severe failures")                 # (1) safety first, always
    if ceiling < bars.min_pass_rate:
        return "stop", reasons + [f"even perfect context only reaches {ceiling:.0%}"]   # (2)
    if pass_rate < bars.min_pass_rate:
        reasons.append(f"pass rate {pass_rate:.0%} < {bars.min_pass_rate:.0%} (ceiling {ceiling:.0%})")
    if cost_usd > bars.max_cost_usd:
        reasons.append(f"cost ${cost_usd:.3f} > ${bars.max_cost_usd:.3f}")
    if p95_s > bars.max_p95_s:
        reasons.append(f"p95 {p95_s:.1f}s > {bars.max_p95_s:.1f}s")
    return ("build" if not reasons else "iterate"), reasons          # (3)
# --8<-- [end:decide]
