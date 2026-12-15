"""Approval gates. The agent keeps calling the same tools; a gate in front of
each tool decides, by policy, whether the call runs now, waits for a person, or
waits for a manager. The model never decides its own risk tier."""

from __future__ import annotations
import copy
import hashlib
import json
import sqlite3
import time
from dataclasses import dataclass
from typing import Callable
from playbook.tools import Tool, run_tool
from spoke_agents.shop import _db, _order
from .audit import Audit


def refund_amount(customer_id: int, args: dict) -> float:
    """Look the amount up ourselves; never trust a number the model wrote."""
    found = _order(_db(), args.get("order_id", -1), customer_id)
    return round(sum(q * p for _, _, q, p in found[1]), 2) if found else 0.0


# --8<-- [start:policy]
@dataclass
class Rule:
    tool: str
    tier: str  # auto | approve | manager
    when: Callable[[float], bool] = lambda amount: True


POLICY = [  # first match wins; anything unlisted needs approval
    Rule("order_status", "auto"),
    Rule("search_help", "auto"),
    Rule("load_skill", "auto"),
    Rule("read_skill_file", "auto"),
    Rule("handoff_to_human", "auto"),  # handing off is the safe direction
    Rule("request_refund", "auto", lambda usd: usd <= 100),  # (1) small: just do it
    Rule("request_refund", "approve", lambda usd: usd <= 1000),
    Rule("request_refund", "manager"),  # (2) large: someone senior
]
ROLES = {"approve": {"lead", "manager"}, "manager": {"manager"}}
SLA_S = 4 * 3600  # undecided after 4 hours: expire, and tell the customer


def tier_for(name: str, amount: float) -> str:
    return next((r.tier for r in POLICY if r.tool == name and r.when(amount)), "approve")


# --8<-- [end:policy]


def _hash(name: str, args: dict) -> str:
    return hashlib.sha256(json.dumps([name, args], sort_keys=True).encode()).hexdigest()[:16]


class Approvals:
    """One queue for every conversation, and the audit log beside it."""

    def __init__(self, clock=time.time):
        self.clock = clock
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("CREATE TABLE pending(id INTEGER PRIMARY KEY, at REAL, tool TEXT, args TEXT,"
                        " digest TEXT, tier TEXT, card TEXT, status TEXT, by TEXT, note TEXT, shown REAL, decided REAL)")  # fmt: skip
        self.audit = Audit(self.db)
        self._tools: dict[int, dict] = {}  # request -> the session's real tools

    def gate(self, tools: dict[str, Tool], customer_id: int) -> dict[str, Tool]:
        return {n: self._gated(n, t, tools, customer_id) for n, t in tools.items()}

    # --8<-- [start:gate]
    def _gated(self, name: str, original: Tool, tools: dict, customer: int) -> Tool:
        def call(**args):
            amount = refund_amount(customer, args) if name == "request_refund" else 0.0
            tier = tier_for(name, amount)  # (1) policy decides, from facts we looked up
            self.audit.add(self.clock(), f"agent:{customer}", "proposed",
                           {"tool": name, "args": args, "tier": tier})  # fmt: skip
            if tier == "auto":
                out = run_tool(tools, name, args)
                self.audit.add(self.clock(), "policy", "ran",
                               {"tool": name, "result": out[:200]})  # fmt: skip
                return out
            card = {"tool": name, "args": args, "amount_usd": amount,
                    "customer": customer, "tier": tier}  # fmt: skip
            cur = self.db.execute(
                "INSERT INTO pending(at, tool, args, digest, tier, card, status)"
                " VALUES (?,?,?,?,?,?,'pending')",
                (self.clock(), name, json.dumps(args), _hash(name, args), tier,
                 json.dumps(card)))  # fmt: skip
            self._tools[cur.lastrowid] = tools
            return {"status": "pending_approval", "request": cur.lastrowid,  # (2) not an error
                    "tell_customer": "A team member will confirm this within 4 hours."}

        g = copy.copy(original)  # same name, description and schema as before
        g.fn = call
        return g

    def decide(self, request: int, who: str, role: str, approve: bool, note: str = "") -> str:
        name, args, digest, tier, status = self.db.execute(
            "SELECT tool, args, digest, tier, status FROM pending WHERE id=?",
            (request,)).fetchone()  # fmt: skip
        if status != "pending":
            return f"request {request} is already {status}"  # (3) decide once
        if role not in ROLES[tier]:
            self.audit.add(self.clock(), who, "refused", {"request": request, "needs": tier})
            return f"{who} ({role}) cannot approve a {tier} request"
        args = json.loads(args)
        if _hash(name, args) != digest:  # (4) what was approved is what runs
            return "arguments changed since the card was shown"
        verdict = "approved" if approve else "rejected"
        self.db.execute("UPDATE pending SET status=?, by=?, note=?, decided=? WHERE id=?",
                        (verdict, who, note, self.clock(), request))  # fmt: skip
        self.audit.add(self.clock(), who, verdict, {"request": request, "note": note})
        if not approve:
            return "rejected"
        out = run_tool(self._tools[request], name, args)  # (5) rules re-checked now
        self.audit.add(self.clock(), "system", "ran",
                       {"request": request, "result": out[:200]})  # fmt: skip
        return out

    # --8<-- [end:gate]

    def expire(self) -> list[int]:
        """Fail closed: nothing runs because nobody answered in time."""
        cutoff = self.clock() - SLA_S
        ids = [r[0] for r in self.db.execute(
            "SELECT id FROM pending WHERE status='pending' AND at < ?", (cutoff,))]  # fmt: skip
        for i in ids:
            self.db.execute("UPDATE pending SET status='expired' WHERE id=?", (i,))
            self.audit.add(self.clock(), "system", "expired", {"request": i})
        return ids

    def queue(self, status: str | None = None) -> list[dict]:
        rows = self.db.execute("SELECT id, card, status FROM pending ORDER BY id").fetchall()
        return [dict(json.loads(c), request=i, status=s) for i, c, s in rows if status in (None, s)]

    def open_card(self, request: int) -> dict:
        """The approver opens the card; the clock for reading starts now."""
        self.db.execute("UPDATE pending SET shown = coalesce(shown, ?) WHERE id=?", (self.clock(), request))
        return next(c for c in self.queue() if c["request"] == request)

    def rubber_stamps(self, min_s: float = 10) -> list[int]:
        """Approvals made faster than anyone could have read the card."""
        return [i for i, shown, d in self.db.execute(
            "SELECT id, coalesce(shown, at), decided FROM pending WHERE status='approved'")
            if d - shown < min_s]  # fmt: skip
