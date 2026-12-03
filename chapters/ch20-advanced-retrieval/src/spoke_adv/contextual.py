"""Contextual retrieval: give every chunk a sentence that says where it sits."""

from __future__ import annotations
import hashlib
import json
import pathlib
from playbook import llm

# --8<-- [start:context]
CONTEXT = """<document>
{doc}
</document>
Here is a chunk from that document:
<chunk>
{chunk}
</chunk>
Write one short sentence that situates this chunk within the document, to improve
search retrieval of the chunk. Answer only with the sentence."""


class ContextWriter:
    def __init__(self, cache: pathlib.Path, model: str = "fast"):
        self.cache, self.model = cache, model
        self.memo = json.loads(cache.read_text()) if cache.exists() else {}

    def context(self, doc_text: str, chunk_text: str) -> str:
        key = hashlib.sha256(
            (doc_text + "\x1f" + chunk_text).encode()
        ).hexdigest()[:16]
        if key not in self.memo:  # (1) pay once per chunk version
            prompt = CONTEXT.format(doc=doc_text, chunk=chunk_text)
            self.memo[key] = llm.complete(
                self.model, "You write retrieval context.", prompt, max_tokens=80
            ).text.strip()
            self.cache.write_text(json.dumps(self.memo))
        return self.memo[key]


# --8<-- [end:context]


def free_context(title: str, heading: str, doc_text: str) -> str:
    """The no-model version: title, heading path and the document's first sentence."""
    first = next(
        (
            l
            for l in doc_text.splitlines()
            if l and not l.startswith(("#", "|", "-"))
        ),
        "",
    )
    return f"{title} > {heading}. {first.split('. ')[0]}."
