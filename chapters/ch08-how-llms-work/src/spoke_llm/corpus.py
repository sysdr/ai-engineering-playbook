"""The text everything in this chapter learns from: Spoke & Chain's help center and product pages."""

from __future__ import annotations

from playbook.data import spoke_data


def text() -> str:
    parts = []
    for folder in ("help", "products"):
        for p in sorted((spoke_data() / folder).glob("*.md")):
            parts.append(p.read_text().split("---", 2)[-1].strip())
    return "\n\n".join(parts)
