"""A UI review as code: each screen lists what it shows; rules say what it must show."""

from __future__ import annotations

SCREENS = {
    "v1 inbox": {"shows": {"draft reply", "send button"}, "actions": ["send a quote"],
                 "slow_steps": ["check calendar", "look up parts"]},
    "v2 inbox": {"shows": {"draft reply", "send button", "edit before send", "why this job",
                           "price list source", "activity feed", "undo", "progress steps",
                           "hand to a mechanic"},
                 "actions": ["send a quote", "book a repair slot"],
                 "slow_steps": ["check calendar", "look up parts"]},
}
IRREVERSIBLE = {"send a quote", "order parts", "cancel a booking"}


# --8<-- [start:review]
def review(screen: dict) -> list[str]:
    s, out = screen["shows"], []
    if any(a in IRREVERSIBLE for a in screen["actions"]) and "edit before send" not in s:
        out.append("irreversible action with no chance to edit first")          # (1)
    if any(a not in IRREVERSIBLE for a in screen["actions"]) and "undo" not in s:
        out.append("automatic action with no undo")
    if screen["slow_steps"] and "progress steps" not in s:
        out.append("slow steps with no progress shown")                         # (2)
    if not s & {"why this job", "price list source"}:
        out.append("no reason or source shown for the AI's answer")             # (3)
    if "hand to a mechanic" not in s:
        out.append("no way to hand over to a person")
    return out
# --8<-- [end:review]
