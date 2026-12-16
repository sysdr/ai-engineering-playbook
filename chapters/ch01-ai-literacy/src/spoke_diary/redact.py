"""Strip personal data from text before it goes to an assistant you do not control."""

from __future__ import annotations

import re

# --8<-- [start:redact]
PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){13,19}\b")),           # (1) checked with Luhn below
    ("PHONE", re.compile(r"(?<!\w)(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}\b")),
    ("ADDRESS", re.compile(r"\b\d{1,5} [A-Z][a-z]+(?: [A-Z][a-z]+)* "
                           r"(?:St|Ave|Rd|Blvd|Lane|Way)\b")),
]


def luhn_ok(digits: str) -> bool:
    nums = [int(c) for c in digits if c.isdigit()][::-1]
    doubled = [n if i % 2 == 0 else (n * 2 - 9 if n * 2 > 9 else n * 2)
               for i, n in enumerate(nums)]
    total = sum(doubled)
    return total % 10 == 0


def redact(text: str) -> tuple[str, list[str]]:
    """Replace personal data with typed placeholders; also return what was removed."""
    found: list[str] = []
    for kind, pattern in PATTERNS:
        def swap(m: re.Match, kind: str = kind) -> str:
            if kind == "CARD" and not luhn_ok(m.group()):
                return m.group()                                  # (2) an order number, not a card
            found.append(kind)
            return f"[{kind}]"
        text = pattern.sub(swap, text)
    return text, found
# --8<-- [end:redact]
