"""Forty supplier invoices in three layouts, with the true values for each field."""

from __future__ import annotations

import datetime as dt
import random

SUPPLIERS = ["Ridgeline Components", "Northgate Tires", "Alder Cycle Supply", "Kestrel Apparel"]
ITEMS = [("RC-HB-31", "Alloy handlebar 780mm", 38.50), ("NG-TR-700", "Road tire 700x32", 21.75),
         ("AC-CH-12", "12-speed chain", 29.90), ("KA-JR-M", "Club jersey, medium", 44.00),
         ("RC-ST-90", "Stem 90mm", 31.20), ("NG-TU-29", "Tube 29 x 2.4", 6.40),
         ("AC-BP-05", "Disc brake pads, pair", 12.80), ("KA-GL-L", "Winter gloves, large", 27.60)]


def make(n: int = 40, seed: int = 5) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        supplier = SUPPLIERS[i % 4]
        date = dt.date(2026, 9, 1) + dt.timedelta(days=rng.randint(0, 80))
        due = date + dt.timedelta(days=rng.choice([30, 45]))
        lines = [{"sku": s, "description": d, "qty": rng.randint(2, 40), "unit_price": p}
                 for s, d, p in rng.sample(ITEMS, rng.randint(1, 4))]
        sub = round(sum(x["qty"] * x["unit_price"] for x in lines), 2)
        tax = round(sub * 0.0825, 2)
        po = f"PO-{rng.randint(4000, 4999)}" if rng.random() < 0.6 else None
        truth = {"supplier": supplier, "invoice_number": f"INV-{26000 + i * 7}", "invoice_date": date.isoformat(),
                 "due_date": due.isoformat(), "po_number": po, "lines": lines, "subtotal": sub, "tax": tax,
                 "total": round(sub + tax, 2)}
        out.append({"id": i, "text": render(truth, i % 3), "truth": truth})
    return out


def render(t: dict, layout: int) -> str:
    d, due = dt.date.fromisoformat(t["invoice_date"]), dt.date.fromisoformat(t["due_date"])
    if layout == 0:
        rows = "\n".join(f"{x['sku']:10s} {x['description']:24s} {x['qty']:>4d} x {x['unit_price']:>7.2f}"
                         f" = {x['qty'] * x['unit_price']:>9,.2f}" for x in t["lines"])
        po = f"\nYour PO: {t['po_number']}" if t["po_number"] else ""
        return (f"{t['supplier'].upper()}\nINVOICE {t['invoice_number']}\nDate: {d:%B %d, %Y}\n"
                f"Payment due: {due:%m/%d/%Y}{po}\nBill to: Spoke & Chain, 410 Market St\n\n{rows}\n\n"
                f"Subtotal ${t['subtotal']:,.2f}\nSales tax 8.25% ${t['tax']:,.2f}\nTOTAL DUE ${t['total']:,.2f}")
    if layout == 1:
        rows = "\n".join(f"| {x['sku']} | {x['description']} | {x['qty']} | ${x['unit_price']:.2f} |"
                         for x in t["lines"])
        po = f"PO reference {t['po_number']}. " if t["po_number"] else ""
        return (f"From: {t['supplier']} billing\nInvoice number {t['invoice_number']}, issued "
                f"{d:%d %b %Y}. {po}Net {(due - d).days} days.\n\n| SKU | Item | Qty | Unit |\n{rows}\n\n"
                f"Goods: {t['subtotal']:.2f} USD. Tax: {t['tax']:.2f} USD. Amount payable: {t['total']:.2f} USD.")
    items = "; ".join(f"{x['qty']} x {x['description']} ({x['sku']}) at ${x['unit_price']:.2f}"
                      for x in t["lines"])
    po = f" against purchase order {t['po_number']}" if t["po_number"] else ""
    return (f"Hi Spoke & Chain team, please find our invoice {t['invoice_number']} dated {d.isoformat()}"
            f"{po}: {items}. That comes to ${t['subtotal']:,.2f} plus ${t['tax']:,.2f} tax, "
            f"${t['total']:,.2f} in total, due by {due:%A, %B %d}. Thanks, accounts at {t['supplier']}")
