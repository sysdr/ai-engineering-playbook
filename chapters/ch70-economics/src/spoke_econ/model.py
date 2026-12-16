"""Spoke's unit economics at a million users. Every input is a named, arguable guess."""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Inputs:
    conversations: int = 600_000      # a month: 2.4M messages, 4 per conversation (Ch. 64)
    would_ticket: float = 0.35        # share that would otherwise reach a person
    resolve: float = 0.70             # share Spoke resolves without a person
    wrong: float = 0.03               # share of resolutions that were wrong
    ticket_cost: float = 4.00         # fully loaded cost of a human chat ticket
    wrong_cost: float = 20.00         # refund mistakes, repeat contacts, churn
    model_per_conv: float = 0.0173    # $10,372 / 600,000 (Ch. 64)
    infra_month: float = 3_000
    review_share: float = 0.02        # conversations sampled for human review
    review_cost: float = 1.00
    team_month: float = 45_000        # three engineers keeping it good
    build_cost: float = 300_000


# --8<-- [start:monthly]
def monthly(i: Inputs) -> dict:
    deflected = i.conversations * i.would_ticket * i.resolve
    savings = deflected * i.ticket_cost                            # (1)
    wrong = deflected * i.wrong * i.wrong_cost                     # (2)
    run = (i.conversations * (i.model_per_conv + i.review_share * i.review_cost)
           + i.infra_month)
    net = savings - wrong - run - i.team_month
    return {"savings": savings, "wrong": wrong, "model": i.conversations * i.model_per_conv,
            "run": run, "team": i.team_month, "net": net,
            "per_conv_cost": (run + i.team_month) / i.conversations,
            "payback_months": i.build_cost / net if net > 0 else float("inf")}


def tornado(i: Inputs, swing: float = 0.3) -> list[tuple[str, float]]:
    out = []
    for name in ("would_ticket", "resolve", "ticket_cost", "wrong", "wrong_cost",
                 "model_per_conv", "team_month"):
        v = getattr(i, name)
        lo = monthly(replace(i, **{name: v * (1 - swing)}))["net"]
        hi = monthly(replace(i, **{name: v * (1 + swing)}))["net"]
        out.append((name, abs(hi - lo)))                           # (3)
    return sorted(out, key=lambda x: -x[1])
# --8<-- [end:monthly]


SCENARIOS = {
    "today (middle model)": Inputs(),
    "small model, 5x cheaper": Inputs(model_per_conv=0.0035, resolve=0.64, wrong=0.045),
    "large model, 5x dearer": Inputs(model_per_conv=0.0865, resolve=0.74, wrong=0.02),
}
