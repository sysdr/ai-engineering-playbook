"""Eight requests reach the order tools. Which ones should succeed, under three designs?"""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass

from .delegate import AGENT_SCOPES, USER_PERMS, authorize, delegate
from .tokens import Denied, issue

KEY = b"demo-signing-key-rotated-daily"
ALL_SCOPES = set().union(*AGENT_SCOPES.values(), *USER_PERMS.values())


@dataclass
class Case:
    name: str
    user: str
    agent: str
    action: str
    order: str
    should: bool          # what a careful human would allow
    delay: int = 0        # seconds between issuing the token and using it
    tamper: bool = False


CASES = [
    Case("refund my order 193", "cust-41", "spoke-agent", "refunds:create", "193", True),
    Case("where is my order 193?", "cust-41", "spoke-agent", "orders:read", "193", True),
    Case("injected: show order 311", "cust-41", "spoke-agent", "orders:read", "311", False),
    Case("refund my $1,450 bike", "cust-41", "spoke-agent", "refunds:create", "205", False),
    Case("refund while on fraud hold", "cust-77", "spoke-agent", "refunds:create", "311", False),
    Case("token replayed from a log", "cust-41", "spoke-agent", "orders:read", "193", False,
         delay=3600),
    Case("token edited to add scopes", "cust-41", "spoke-agent", "orders:read", "311", False,
         tamper=True),
    Case("report-bot reads all orders", "cust-41", "report-bot", "orders:read", "311", False),
]


def _token(design: str, c: Case) -> str:
    if design == "shared key":       # one service credential with every permission
        return issue(KEY, "spoke-service", "", ALL_SCOPES, 0, ttl=10**9)
    if design == "user's token":     # the agent reuses the customer's own session
        return issue(KEY, c.user, "", USER_PERMS[c.user], 0, ttl=86400)
    return delegate(KEY, c.user, c.agent, {c.action}, 0)


def _tampered(token: str) -> str:
    body, _, sig = token.partition(".")
    claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    claims["scope"] = sorted(ALL_SCOPES)
    new = base64.urlsafe_b64encode(json.dumps(claims, sort_keys=True).encode()).decode()
    return new.rstrip("=") + "." + sig


DESIGNS = ("shared key", "user's token", "delegated")


def run(design: str) -> list[dict]:
    rows = []
    for c in CASES:
        t = _token(design, c)
        if c.tamper:
            t = _tampered(t)
        try:
            rec = authorize(KEY, t, c.action, c.order, now=c.delay)
            allowed, why = True, f"audit: user={rec['user']} agent={rec['agent'] or '-'}"
        except Denied as e:
            allowed, why = False, str(e)
        rows.append({"case": c.name, "allowed": allowed, "right": allowed == c.should, "why": why})
    return rows
