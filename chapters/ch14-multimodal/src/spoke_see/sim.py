"""An offline vision model that reads text only if it is big enough in the pixels it receives.

The rule of thumb it follows: text under about 9 pixels tall is unreliable for vision models,
and under about 6 it is unreadable. Between the two, it guesses, as real models do."""

from __future__ import annotations

from playbook import llm

from .images import decode
from .screens import H, cases


def model() -> llm.FakeLLM:
    by_q = {c["question"]: c for c in cases()}

    def respond(msgs):
        content = msgs[-1]["content"]
        q = next(b["text"] for b in content if b["type"] == "text")
        img = decode(next(b for b in content if b["type"] == "image_url"))
        c = by_q[q]
        px = c["size"] * img.height / H                     # text height after resizing
        if px >= 9:
            return c["answer"]
        if px >= 6:
            return c["answer"][:-1] + ("8" if c["answer"][-1] != "8" else "3")   # a confident misread
        return "I can't read that text clearly. Could you send a sharper screenshot?"
    return llm.FakeLLM(respond)
