"""An offline model with production habits: variable latency, overload errors, the odd hang,
and different words every time. The service is tested against this, not against a perfect fake."""

from __future__ import annotations

import random
import threading
import time

from playbook import llm

from .calls import TransientError

GOOD = [
    "I'm sorry order {o} is late. I've asked our warehouse to trace it today and will email you by "
    "tomorrow with an update.",
    "Sorry for the wait on order {o}. It left our warehouse on Monday; I've opened a trace with the "
    "carrier and will update you within one business day.",
    "Apologies, order {o} should have reached you by now. I'm checking with the carrier and will "
    "write back tomorrow with what they say.",
]
BAD = [
    "Sorry about that! We have refunded order {o} in full.",            # promises a refund
    "Sorry for the delay with order [ORDER_ID]. We'll look into it.",   # placeholder left in
]


class FlakyModel(llm.FakeLLM):
    def __init__(self, seed: int = 0, error_rate: float = 0.1, hang_rate: float = 0.03,
                 bad_rate: float = 0.1, latency: tuple[float, float] = (0.02, 0.12),
                 hang_seconds: float = 2.0):
        self.rng, self.lock = random.Random(seed), threading.Lock()
        self.error_rate, self.hang_rate, self.bad_rate = error_rate, hang_rate, bad_rate
        self.latency, self.hang_seconds = latency, hang_seconds
        super().__init__(self._respond)

    def _respond(self, msgs):
        with self.lock:                                   # one random stream, many threads
            r, wait = self.rng.random(), self.rng.uniform(*self.latency)
            bad, pick = self.rng.random() < self.bad_rate, self.rng.random()
        order = msgs[-1]["content"].split()[1].rstrip(".")
        if r < self.error_rate:
            time.sleep(wait / 4)
            raise TransientError("529 overloaded")
        time.sleep(self.hang_seconds if r < self.error_rate + self.hang_rate else wait)
        pool = BAD if bad else GOOD
        return pool[int(pick * len(pool))].format(o=order)
