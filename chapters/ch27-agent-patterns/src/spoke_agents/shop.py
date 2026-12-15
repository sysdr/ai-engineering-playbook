"""Spoke's shop as tools: what a support agent may look up and do for one customer.

The signed-in customer comes from the session, never from the model, so a
prompt cannot make Spoke read someone else's order.
"""

from __future__ import annotations
import datetime as dt
import sqlite3
from dataclasses import dataclass, field
from playbook.data import spoke_data
from playbook.tools import Tool, tool

TODAY = dt.date(2026, 12, 3)
WINDOW_DAYS = {"bike": 30, "e-bike battery": 14}  # everything else: 60


@dataclass
class Session:
    customer_id: int
    actions: sqlite3.Connection = field(
        default_factory=lambda: sqlite3.connect(":memory:", check_same_thread=False)
    )

    def __post_init__(self):
        self.actions.execute(
            "CREATE TABLE IF NOT EXISTS refunds(order_id INTEGER, amount REAL,"
            " reason TEXT, state TEXT)"
        )


def _db() -> sqlite3.Connection:
    return sqlite3.connect(
        f"file:{spoke_data() / 'spoke.db'}?mode=ro", uri=True, check_same_thread=False
    )  # read-only, so subagent threads (Chapter 31) can share it


def _order(con, order_id: int, customer_id: int):
    row = con.execute(
        "SELECT id, status, ordered_at, channel FROM orders"
        " WHERE id = ? AND customer_id = ?",
        (order_id, customer_id),
    ).fetchone()
    if not row:
        return None
    items = con.execute(
        "SELECT p.name, p.category, i.qty, i.unit_price_usd FROM order_items i"
        " JOIN products p ON p.sku = i.sku WHERE i.order_id = ?",
        (order_id,),
    ).fetchall()
    return row, items


def make_tools(session: Session, retriever=None) -> dict[str, Tool]:
    con = _db()

    # --8<-- [start:tools]
    @tool
    def order_status(order_id: int) -> dict:
        """Look up one of the signed-in customer's orders by its number:
        status, order date and items. Use when the customer mentions an order."""
        found = _order(con, order_id, session.customer_id)
        if not found:  # (1) same answer for "not yours" and "does not exist"
            return {"error": f"No order {order_id} on this customer's account."}
        (oid, status, ordered, channel), items = found
        return {"order_id": oid, "status": status, "ordered_at": ordered,
                "items": [{"name": n, "qty": q, "price_usd": p}
                          for n, _, q, p in items]}  # fmt: skip

    @tool
    def search_help(query: str) -> list:
        """Search the public help center. Use for policies, how-tos, prices of
        services and store information. Returns up to 3 passages with ids."""
        chunks, _ = retriever.retrieve(query, ["public"], k=3)
        return [{"doc": c.doc_id, "text": c.text[:600]} for c in chunks]

    @tool
    def request_refund(order_id: int, reason: str) -> dict:
        """Start a refund for a delivered order inside its return window.
        Only call after the customer has clearly asked for a refund."""
        found = _order(con, order_id, session.customer_id)
        if not found:
            return {"error": f"No order {order_id} on this customer's account."}
        (oid, status, ordered, _), items = found
        if status != "delivered":  # (2) rules live in code, not in the prompt
            return {"error": f"Order {oid} is {status}; only delivered orders."}
        age = (TODAY - dt.date.fromisoformat(ordered)).days
        window = min(_window(cat) for _, cat, _, _ in items)
        if age > window:
            return {"error": f"Order {oid} is {age} days old; window {window}."}
        amount = round(sum(q * p for _, _, q, p in items), 2)
        session.actions.execute(
            "INSERT INTO refunds VALUES (?, ?, ?, 'requested')",
            (oid, amount, reason),
        )
        return {"refund": "requested", "order_id": oid, "amount_usd": amount}

    # --8<-- [end:tools]
    return {t.name: t for t in (order_status, search_help, request_refund)}


def _window(category: str) -> int:
    if category.startswith("bike"):
        return WINDOW_DAYS["bike"]
    if category == "e-bike" or "battery" in category:
        return WINDOW_DAYS["e-bike battery"]
    return 60


def recent_order(customer_id: int) -> int | None:
    """Helper for demos and tests: the customer's newest delivered order."""
    row = _db().execute(
        "SELECT id FROM orders WHERE customer_id = ? AND status = 'delivered'"
        " ORDER BY ordered_at DESC LIMIT 1",
        (customer_id,),
    ).fetchone()
    return row[0] if row else None
