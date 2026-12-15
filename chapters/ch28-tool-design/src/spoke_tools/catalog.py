"""Two tool sets for the same shop: twelve that grew over time, four designed."""

from __future__ import annotations

# name -> (description, parameters). Only the interface matters for selection.
SPRAWL = {
    "get_order": ("Gets an order.", {"id": "string"}),
    "get_order_details": ("Get order details.", {"order": "string"}),
    "lookup_order_by_id": ("Lookup order by id.", {"order_id": "integer"}),
    "order_info": ("Order info for the customer.", {"q": "string"}),
    "check_shipping": ("Checks shipping.", {"order_id": "integer"}),
    "track_package": ("Track a package.", {"tracking": "string"}),
    "get_refund_status": ("Refund status.", {"order_id": "integer"}),
    "refund_order": ("Refund.", {"order_id": "integer", "amount": "number"}),
    "cancel_order": ("Cancel.", {"order_id": "integer"}),
    "search_kb": ("Search the knowledge base.", {"query": "string"}),
    "search_faq": ("Search FAQ.", {"query": "string"}),
    "get_policy": ("Get a policy.", {"name": "string"}),
}

# --8<-- [start:designed]
DESIGNED = {
    "order_status": (
        "Look up one of the signed-in customer's orders: status, items, "
        "tracking and any refund in progress. Use whenever the customer asks "
        "where an order is, what was in it, or what happened to a refund.",
        {"order_id": "integer"},
    ),
    "search_help": (
        "Search the public help center for policies, how-tos, service prices "
        "and store hours. Use for any question that is not about one order.",
        {"query": "string"},
    ),
    "change_order": (
        "Ask to cancel, return or refund one order. Use only after the "
        "customer clearly asks for that change. Large refunds wait for staff.",
        {"order_id": "integer", "action": ["cancel", "return", "refund"],
         "reason": "string"},
    ),  # fmt: skip
    "handoff_to_human": (
        "Pass the conversation to a person. Use when the customer asks for "
        "one, is upset, or the request is outside what the other tools do.",
        {"summary": "string"},
    ),
}
# --8<-- [end:designed]

# Which designed tool answers each sprawl tool's job (for scoring the sprawl set)
SAME_JOB = {
    "order_status": {"get_order", "get_order_details", "lookup_order_by_id",
                     "order_info", "check_shipping", "track_package",
                     "get_refund_status"},
    "search_help": {"search_kb", "search_faq", "get_policy"},
    "change_order": {"refund_order", "cancel_order"},
    "handoff_to_human": set(),
}  # fmt: skip
