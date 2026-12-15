"""A resilient model client, tested against a provider that misbehaves the
way real ones do: overloads, rate limits, slow responses and a 25-minute
partial outage. Time is simulated, so a day runs in a second."""

from __future__ import annotations
import random
from dataclasses import dataclass


class ProviderError(Exception):
    def __init__(self, status: int, retry_after: float | None = None):
        super().__init__(f"HTTP {status}")
        self.status, self.retry_after = status, retry_after


RETRYABLE = {408, 429, 500, 502, 503, 529}  # never retry 400 or 401: it will fail again


@dataclass
class Provider:
    name: str
    outage: tuple[float, float] = (0, 0)  # seconds of the day when it is degraded
    outage_fail: float = 0.6
    base_fail: float = 0.006
    p50_ms: float = 2200
    rng: random.Random = None

    def call(self, now: float, timeout_s: float) -> float:
        """Returns seconds taken, or raises. A slow reply past the timeout is a timeout."""
        rng = self.rng
        down = self.outage[0] <= now < self.outage[1]
        if rng.random() < (self.outage_fail if down else self.base_fail):
            status = rng.choice([529, 529, 500, 503]) if down else rng.choice([529, 500, 429])
            raise ProviderError(status, retry_after=2.0 if status == 429 else None)
        took = self.p50_ms / 1000 * rng.lognormvariate(0, 0.35) * (3 if down else 1)
        if took > timeout_s:
            raise ProviderError(408)
        return took


# --8<-- [start:retry]
def backoff(attempt: int, rng: random.Random, base=0.5, cap=8.0) -> float:
    """Exponential backoff with full jitter: spreads retries out, so a crowd
    of clients does not hammer a struggling provider in lockstep."""
    return rng.uniform(0, min(cap, base * 2**attempt))


def with_retries(provider, now, rng, deadline_s=12.0, per_try_s=8.0, max_tries=3):
    """Returns (seconds spent, attempts). Raises when the budget is gone."""
    spent, last = 0.0, None
    for attempt in range(max_tries):
        timeout = min(per_try_s, deadline_s - spent)  # (1) never outlive the deadline
        if timeout <= 0.5:
            break
        try:
            return spent + provider.call(now + spent, timeout), attempt + 1
        except ProviderError as e:
            last = e
            spent += timeout if e.status == 408 else 0.3
            if e.status not in RETRYABLE:
                break
            spent += e.retry_after or backoff(attempt, rng)  # (2) the server knows best
    err = last or ProviderError(408)
    err.spent, err.attempts = spent, attempt + 1
    raise err
# --8<-- [end:retry]


# --8<-- [start:breaker]
class Breaker:
    """After `threshold` failures in `window_s`, stop calling the provider for
    `cooldown_s`; then let one request through to test it (half-open)."""

    def __init__(self, threshold=5, window_s=30.0, cooldown_s=60.0):
        self.threshold, self.window, self.cooldown = threshold, window_s, cooldown_s
        self.failures: list[float] = []
        self.open_until, self.probing = 0.0, False

    def allow(self, now: float) -> bool:
        if now < self.open_until:
            return False  # open: fail fast
        if self.open_until and not self.probing:
            self.probing = True  # half-open: this request is the probe
        return True

    def record(self, now: float, ok: bool) -> None:
        if ok:
            self.failures, self.open_until, self.probing = [], 0.0, False  # closed
            return
        self.failures = [t for t in self.failures if now - t < self.window] + [now]
        if self.probing or len(self.failures) >= self.threshold:
            self.open_until, self.failures, self.probing = now + self.cooldown, [], False


# --8<-- [end:breaker]


DEGRADED = ("I'm having trouble answering right now. Here is our help center: "
            "spokeandchain.example/help. I've opened ticket {t} so a person can follow up.")  # fmt: skip


@dataclass
class Outcome:
    ok: bool  # the customer got a real answer
    degraded: bool  # the customer got the degraded reply instead of an error
    seconds: float
    attempts: int
    served_by: str


# --8<-- [start:serve]
def serve(now, primary, backup, breaker, rng, strategy: str) -> Outcome:
    if strategy == "naive":  # one call, a long default timeout
        try:
            return Outcome(True, False, primary.call(now, 60.0), 1, primary.name)
        except ProviderError:
            return Outcome(False, False, 1.0, 1, "-")
    tried, spent = 0, 0.0
    order = [primary, backup] if strategy != "retries" else [primary]
    for p in order:
        if strategy == "full" and p is primary and not breaker.allow(now):
            continue  # (1) open circuit: skip straight to the backup
        try:
            # the primary leaves half the deadline for the backup
            budget = 6.0 if p is primary and len(order) > 1 else 12.0 - spent
            took, n = with_retries(p, now + spent, rng, deadline_s=budget)
            if p is primary:
                breaker.record(now, True)
            return Outcome(True, False, spent + took, tried + n, p.name)
        except ProviderError as e:
            tried += e.attempts
            spent = min(12.0, spent + e.spent)
            if p is primary:
                breaker.record(now, False)
    degraded = strategy == "full"  # (2) never show a raw error
    return Outcome(False, degraded, spent, tried, "degraded" if degraded else "-")
# --8<-- [end:serve]


def day(strategy: str, per_minute: int = 20, seed: int = 44) -> list[Outcome]:
    rng = random.Random(seed)
    outage = (14 * 3600, 14 * 3600 + 25 * 60)  # 14:00 to 14:25
    primary = Provider("anthropic", outage, rng=random.Random(seed + 1))
    backup = Provider("backup-region", base_fail=0.01, p50_ms=2600, rng=random.Random(seed + 2))
    breaker = Breaker()
    out = []
    for i in range(24 * 60 * per_minute):
        now = i * 60 / per_minute
        out.append(serve(now, primary, backup, breaker, rng, strategy))
    return out
