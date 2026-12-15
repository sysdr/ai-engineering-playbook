"""The invoice schema, and the checks a schema cannot express."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, Field


# --8<-- [start:schema]
class Line(BaseModel):
    sku: str
    description: str
    qty: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class Invoice(BaseModel):
    supplier: str
    invoice_number: str
    invoice_date: dt.date                                  # (1) "2026-11-19", nothing else
    due_date: dt.date
    po_number: str | None = None                           # (2) optional, never invented
    lines: list[Line] = Field(min_length=1)
    subtotal: float
    tax: float
    total: float
# --8<-- [end:schema]


# --8<-- [start:checks]
def business_checks(inv: Invoice, source: str) -> list[str]:
    """Rules that need arithmetic or the source. Each message says what to fix."""
    errors = []
    lines = round(sum(x.qty * x.unit_price for x in inv.lines), 2)
    if abs(lines - inv.subtotal) > 0.01:
        errors.append(f"line items add up to {lines:.2f} "
                      f"but subtotal is {inv.subtotal:.2f}")
    if abs(inv.subtotal + inv.tax - inv.total) > 0.01:             # (1) arithmetic
        errors.append(f"subtotal + tax = {inv.subtotal + inv.tax:.2f} "
                      f"but total is {inv.total:.2f}")
    if inv.due_date < inv.invoice_date:
        errors.append("due_date is before invoice_date")
    for field in ("invoice_number", "po_number"):
        value = getattr(inv, field)
        if value and value not in source:                          # (2) grounding
            errors.append(f"{field} {value!r} is not in the invoice text; use null")
    for x in inv.lines:
        if x.sku not in source:
            errors.append(f"sku {x.sku!r} does not appear in the invoice text")
    return errors
# --8<-- [end:checks]
