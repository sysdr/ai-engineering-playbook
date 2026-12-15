"""Delegation: an agent may do only what both it and the customer are allowed to do."""

from __future__ import annotations

from .tokens import Denied, issue, verify

AGENT_SCOPES = {   # what each agent is built to do, set by the platform team
    "spoke-agent": {"orders:read", "refunds:create", "tickets:create"},
    "report-bot": {"orders:read:all"},
}
USER_PERMS = {     # what each person may do in the shop
    "cust-41": {"orders:read", "refunds:create", "tickets:create", "profile:write"},
    "cust-77": {"orders:read", "tickets:create"},          # account on fraud hold
    "staff-03": {"orders:read", "orders:read:all", "refunds:create", "refunds:approve"},
}
ORDERS = {"193": ("cust-41", 89.0), "205": ("cust-41", 1450.0), "311": ("cust-77", 64.0)}
REFUND_LIMIT = 200.0     # above this a person must approve (Chapter 37)


# --8<-- [start:delegate]
def delegate(key: bytes, user: str, agent: str, asked: set[str], now: float) -> str:
    allowed = AGENT_SCOPES[agent] & USER_PERMS.get(user, set())     # (1)
    return issue(key, user, agent, asked & allowed, now)              # (2)


def authorize(key: bytes, token: str, action: str, order: str, now: float) -> dict:
    c = verify(key, token, now)
    if action not in c["scope"]:
        raise Denied(f"scope {action} not granted")
    owner, amount = ORDERS[order]
    if owner != c["sub"] and "orders:read:all" not in c["scope"]:
        raise Denied(f"order {order} belongs to someone else")       # (3)
    if action == "refunds:create" and amount > REFUND_LIMIT and c["act"]:    # (4)
        raise Denied(f"refund of ${amount:,.0f} needs a person to approve")
    return {"user": c["sub"], "agent": c["act"], "action": action, "order": order}
# --8<-- [end:delegate]
