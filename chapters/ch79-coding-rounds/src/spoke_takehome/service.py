"""Answer a question from the help articles, cite them, or say it cannot."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from playbook import llm

from .index import BM25, load, tokens

SYSTEM = ("Answer the customer's question using only the sources. Cite each source you use "
          "as [id]. If the sources do not answer it, reply exactly: NOT_FOUND")
NOT_FOUND = "I can't find that in our help center. I'll pass you to a person."


@dataclass
class Answer:
    text: str
    citations: list[str] = field(default_factory=list)
    retrieved: list[str] = field(default_factory=list)
    abstained: bool = False


# --8<-- [start:answer]
def answer(question: str, index: BM25, docs: dict[str, str],
           threshold: float = 5.0, model: str = "small") -> Answer:
    hits = index.search(question, k=3)
    retrieved = [d for d, _ in hits]
    if not hits or hits[0][1] < threshold:                                   # (1)
        return Answer(NOT_FOUND, [], retrieved, abstained=True)
    sources = "\n\n".join(f"[{d}]\n{docs[d][:1500]}" for d in retrieved)
    reply = llm.complete(model, SYSTEM, f"Sources:\n{sources}\n\nQuestion: {question}")
    cited = re.findall(r"\[([a-z0-9-]+)\]", reply.text)
    if "NOT_FOUND" in reply.text or not cited:
        return Answer(NOT_FOUND, [], retrieved, abstained=True)
    if any(c not in retrieved for c in cited):                               # (2)
        return Answer(NOT_FOUND, [], retrieved, abstained=True)
    return Answer(reply.text, sorted(set(cited)), retrieved)
# --8<-- [end:answer]


def extractive(msgs) -> str:
    """Offline model: quote the sentence that best matches the question, and cite it."""
    user = msgs[-1]["content"]
    q = set(tokens(user.rsplit("Question:", 1)[-1]))
    best, best_id, best_n = "", "", 0
    body = user.split("Sources:\n", 1)[1].rsplit("\n\nQuestion:", 1)[0]
    for rank, block in enumerate(re.split(r"\n\n(?=\[)", body)):
        doc_id = block[1:block.index("]")]
        for sent in re.split(r"(?<=[.!?])\s+|\n+", block[block.index("]") + 1:]):
            if sent.lstrip().startswith(("#", "|")) or len(sent.split()) < 6:
                continue                                    # headings, tables, fragments
            n = len(q & set(tokens(sent))) - 0.5 * rank      # prefer the top source
            if n > best_n:
                best, best_id, best_n = re.sub(r"[#*|]+|\s+", " ", sent).strip(), doc_id, n
    return f"{best} [{best_id}]" if best_n > 0 else "NOT_FOUND"


def offline() -> llm.FakeLLM:
    return llm.FakeLLM(extractive)
