"""One model call, made safe: a deadline, a few retries with backoff, and a clear failure."""

from __future__ import annotations

import asyncio
import random
from collections.abc import Awaitable, Callable


class ModelUnavailable(RuntimeError):
    """Raised after the last attempt. The caller decides what the user sees."""


class TransientError(RuntimeError):
    """A failure worth retrying: rate limit, overload, dropped connection."""


# --8<-- [start:retry]
async def call_with_retry(fn: Callable[[], Awaitable[str]], *, timeout: float = 10.0,
                          attempts: int = 3, base_delay: float = 0.5,
                          rng: random.Random | None = None) -> str:
    rng = rng or random.Random()
    for attempt in range(1, attempts + 1):
        try:
            return await asyncio.wait_for(fn(), timeout)       # (1) every call has a deadline
        except (TimeoutError, TransientError) as e:
            if attempt == attempts:
                raise ModelUnavailable(f"gave up after {attempts} attempts: {e!r}") from e
            delay = base_delay * 2 ** (attempt - 1)              # (2) 0.5 s, 1 s, 2 s ...
            await asyncio.sleep(delay * rng.uniform(0.5, 1.5))  # (3) jitter spreads the retries
    raise AssertionError("unreachable")
# --8<-- [end:retry]
