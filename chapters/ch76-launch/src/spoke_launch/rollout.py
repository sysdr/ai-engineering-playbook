"""A staged rollout to the shops, with guardrails that decide the next step each week."""

from __future__ import annotations

# --8<-- [start:guard]
GUARDS = {                      # metric: (limit, direction, rollback at)
    "resolved": (0.80, "min", 0.70),
    "edited": (0.15, "max", 0.30),
    "undone": (0.05, "max", 0.10),
    "complaints_per_1k": (2.0, "max", 4.0),
    "cost_per_conv": (0.05, "max", 0.10),
    "p95_s": (3.0, "max", 6.0),
}


def decide(m: dict) -> tuple[str, list[str]]:
    breached, severe = [], False
    for k, (limit, way, worst) in GUARDS.items():
        bad = m[k] < limit if way == "min" else m[k] > limit
        if bad:
            breached.append(f"{k} {m[k]:g}")
            severe |= m[k] < worst if way == "min" else m[k] > worst       # (1)
    if severe:
        return "roll back", breached
    return ("pause and fix" if breached else "continue"), breached        # (2)
# --8<-- [end:guard]


WEEKS = [
    {"week": 1, "shops": 0.05, "resolved": 0.84, "edited": 0.10, "undone": 0.03,
     "complaints_per_1k": 0.8, "cost_per_conv": 0.031, "p95_s": 2.1},
    {"week": 2, "shops": 0.20, "resolved": 0.81, "edited": 0.14, "undone": 0.04,
     "complaints_per_1k": 2.6, "cost_per_conv": 0.032, "p95_s": 2.3,
     "note": "new city shops: many messages not in English"},
    {"week": 3, "shops": 0.20, "resolved": 0.85, "edited": 0.09, "undone": 0.03,
     "complaints_per_1k": 0.9, "cost_per_conv": 0.033, "p95_s": 2.3,
     "note": "fix: detect language, answer in it, cases added to the spec"},
    {"week": 4, "shops": 0.50, "resolved": 0.86, "edited": 0.08, "undone": 0.03,
     "complaints_per_1k": 1.0, "cost_per_conv": 0.031, "p95_s": 2.6},
    {"week": 5, "shops": 1.00, "resolved": 0.86, "edited": 0.08, "undone": 0.03,
     "complaints_per_1k": 1.1, "cost_per_conv": 0.030, "p95_s": 2.8},
]
