"""Ask questions about screenshots at several resolutions, and measure accuracy against cost."""

from __future__ import annotations

from contextlib import nullcontext

from playbook import llm

from . import sim
from .images import prepare
from .screens import cases, draw


# --8<-- [start:ask]
def ask(img, question: str, max_edge: int = 1568, model: str = "smart") -> tuple[str, int]:
    block, tokens = prepare(img, max_edge)
    content = [block, {"type": "text", "text": question}]           # (1) image first, then ask
    system = ("Answer from the screenshot only. Quote text exactly as shown. If you cannot "
              "read it clearly, say so and ask for a sharper screenshot.")   # (2) permission to fail
    reply = llm.complete(model, system, messages=[{"role": "user", "content": content}])
    return reply.text, tokens
# --8<-- [end:ask]


def sweep(edges=(400, 800, 1568), live: bool = False) -> list[dict]:
    images = {}
    rows = []
    with nullcontext() if live else llm.use(sim.model()):
        for edge in edges:
            right = unreadable = wrong = tokens = 0
            cs = cases()
            for c in cs:
                img = images.setdefault(c["screen"], draw(c["screen"]))
                text, t = ask(img, c["question"], edge)
                tokens += t
                if c["answer"].lower() in text.lower():
                    right += 1
                elif "can't read" in text:
                    unreadable += 1
                else:
                    wrong += 1
            n = len(cs)
            rows.append({"edge": edge, "right": right, "unreadable": unreadable, "wrong": wrong,
                         "tokens": tokens / n, "usd_1k": tokens / n * 2.0 / 1e6 * 1000})
    return rows
