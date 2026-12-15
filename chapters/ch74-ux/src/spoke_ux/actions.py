"""A day of actions the intake assistant proposes in one shop, under three UI designs."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Action:
    kind: str
    per_day: int
    reversible: bool     # can staff undo it within ten minutes without anyone noticing?
    error_cost: float    # dollars when a wrong one reaches a customer or supplier


ACTIONS = [
    Action("book a repair slot", 60, True, 5),
    Action("send a quote", 12, False, 20),
    Action("order parts", 5, False, 150),
    Action("cancel a booking", 3, False, 40),
]
ERROR_RATE = 0.08        # share of proposed actions that are wrong
SECONDS_PER_APPROVAL = 10
UNDO_CATCH = 0.5         # share of wrong reversible actions staff spot in the activity feed


# --8<-- [start:attention]
def attention(prompts: int, fresh: float = 0.95, half_life: float = 30) -> float:
    """Average chance an approval catches a wrong action, over a day of prompts."""
    if prompts == 0:
        return 0.0
    return sum(fresh * 0.5 ** (i / half_life) for i in range(prompts)) / prompts   # (1)


def day(design: str) -> dict:
    asks = sum(a.per_day for a in ACTIONS if design == "confirm all"
               or (design == "risk-based" and not a.reversible))
    p_catch = attention(asks)
    leaked = cost = 0.0
    for a in ACTIONS:
        wrong = a.per_day * ERROR_RATE
        if design == "confirm all" or (design == "risk-based" and not a.reversible):
            caught = p_catch                                                     # (2)
        elif design == "risk-based":
            caught = UNDO_CATCH                                                  # (3)
        else:
            caught = 0.0
        leaked += wrong * (1 - caught)
        cost += wrong * (1 - caught) * a.error_cost
    return {"approvals": asks, "attention": p_catch, "leaked": leaked, "cost": cost,
            "staff_min": asks * SECONDS_PER_APPROVAL / 60}
# --8<-- [end:attention]


DESIGNS = ("auto", "confirm all", "risk-based")
