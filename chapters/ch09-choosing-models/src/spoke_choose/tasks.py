"""Prompts and graders for the three tasks. A grader reads only the model's text."""

from __future__ import annotations

import re

from .cases import INTENTS

POLICY = ("Spoke & Chain policy. Returns: bikes 30 days, ridden under 50 miles; parts and clothing 60 days, "
          "unused, tags on; e-bike batteries 14 days, seal unopened; custom builds not returnable. "
          "Mail returns of a complete bike cost $59, taken from the refund; parts ship free; store returns "
          "free. Card refunds take 3 to 5 business days. Price protection: if our price drops within 14 days "
          "of purchase we refund the difference. No price match for marketplaces such as eBay. Gift cards "
          "never expire. Damaged deliveries: report within 7 days with photos. Free tune-up within 60 days. "
          "E-bike batteries ship by ground only, inside the 48 contiguous states.")

SYSTEM = {
    "triage": "Classify the customer message. Reply with exactly one label: " + ", ".join(INTENTS) + ".",
    "reply": "You are Spoke, the support assistant for Spoke & Chain. Answer in at most three sentences, "
             "using only this policy.\n" + POLICY,
    "refund": "Work out the refund in US dollars under this policy. End with a line 'REFUND: <amount>'.\n"
              + POLICY,
}


def grade(case: dict, text: str) -> bool:
    task, expect = case["task"], case["expect"]
    if task == "triage":
        return text.strip().lower().strip(".") == expect
    if task == "reply":
        low = text.lower()
        return all(k.lower() in low for k in expect)
    m = re.search(r"REFUND:\s*\$?([\d,]+(?:\.\d+)?)", text)
    return bool(m) and abs(float(m.group(1).replace(",", "")) - expect) < 0.01
