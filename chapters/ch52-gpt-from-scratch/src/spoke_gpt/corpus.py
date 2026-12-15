"""The text Spoke's model learns from: the shop's own help center and
product pages, about 430 KB. Small enough to train on a laptop CPU in a
minute or two, big enough to learn how the shop writes."""

from __future__ import annotations
import re
from playbook.data import spoke_data


def documents() -> list[tuple[str, str]]:
    out = []
    for folder in ("help", "products"):
        for f in sorted((spoke_data() / folder).glob("*.md")):
            body = re.sub(r"^---\n.*?\n---\n", "", f.read_text(), flags=re.S)  # drop front matter
            out.append((f.stem, body.strip()))
    return out


def split(every: int = 10) -> tuple[str, str]:
    """Every tenth document is held out, so validation text is unseen text."""
    docs = documents()
    train = [d for i, (_, d) in enumerate(docs) if i % every]
    val = [d for i, (_, d) in enumerate(docs) if not i % every]
    return "\n\n".join(train), "\n\n".join(val)
