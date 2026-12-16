"""A simulated provider with realistic failure rates and a virtual clock, so the demo runs in a second."""

from __future__ import annotations

import random

from playbook import llm

from .client import RateLimited, ServerError


class VirtualClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self) -> float:
        return self.t

    def sleep(self, secs: float) -> None:
        self.t += secs


class FlakyProvider:
    """Fails like real APIs do under load: 429s, overloads and timeouts, mostly on the big model."""

    def __init__(self, clock: VirtualClock, seed: int = 1, rate_limit=0.08, server=0.03, timeout=0.02,
                 outage_model: str | None = None):
        self.clock, self.rng = clock, random.Random(seed)
        self.p = (rate_limit, server, timeout)
        self.outage_model = outage_model
        self.calls = 0

    def complete(self, model, msgs, max_tokens, temperature):
        self.calls += 1
        r = self.rng.random()
        rl, se, to = self.p
        if model == self.outage_model:
            self.clock.sleep(0.2)
            raise ServerError("529 overloaded")
        if r < rl:
            self.clock.sleep(0.1)
            raise RateLimited(retry_after=1.0 if self.rng.random() < 0.5 else None)
        if r < rl + se:
            self.clock.sleep(0.3)
            raise ServerError("503 unavailable")
        if r < rl + se + to:
            self.clock.sleep(10.0)                         # the client's timeout fires
            raise TimeoutError("no response in 10s")
        user = msgs[-1]["content"]
        text = f"Answer to: {user}"
        out = 60 + len(user) // 2
        self.clock.sleep((0.35 if model == "fast" else 0.8) + out / (190 if model == "fast" else 95))
        return llm.Reply(text, 450 + len(user) // 4, out)

    def stream(self, model, msgs, max_tokens, temperature):
        self.clock.sleep(0.7)
        for w in f"Answer to: {msgs[-1]['content']}".split(" "):
            yield w + " "
            self.clock.sleep(0.03)
