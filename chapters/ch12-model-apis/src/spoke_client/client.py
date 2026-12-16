"""Client: one call site for every model request in Spoke."""

from __future__ import annotations

import hashlib
import json
import random
import sqlite3
import time
from dataclasses import dataclass, field

from playbook import llm

from .prices import cost


class RateLimited(Exception):
    def __init__(self, retry_after: float | None = None):
        super().__init__("429 rate limited")
        self.retry_after = retry_after


class ServerError(Exception):
    """5xx or overloaded: the provider's problem, usually brief."""


class BadRequest(Exception):
    """4xx other than 429: our problem. Retrying cannot fix it."""


RETRYABLE = (RateLimited, ServerError, TimeoutError, ConnectionError)
PROVIDER_RETRYABLE = {"RateLimitError", "APIConnectionError", "Timeout", "InternalServerError",
                      "ServiceUnavailableError"}          # LiteLLM's names for the same failures


def retryable(e: Exception) -> bool:
    return isinstance(e, RETRYABLE) or type(e).__name__ in PROVIDER_RETRYABLE


# --8<-- [start:cache]
class Cache:
    """Exact-match cache for deterministic calls, in SQLite so it survives restarts."""

    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS c (k TEXT PRIMARY KEY, v TEXT)")

    @staticmethod
    def key(model: str, system: str, user: str, max_tokens: int) -> str:
        raw = json.dumps([model, system, user, max_tokens])   # (1) all that changes the answer
        return hashlib.sha256(raw.encode()).hexdigest()

    def get(self, k: str) -> str | None:
        row = self.db.execute("SELECT v FROM c WHERE k = ?", (k,)).fetchone()
        return row[0] if row else None

    def put(self, k: str, text: str) -> None:
        self.db.execute("INSERT OR REPLACE INTO c VALUES (?, ?)", (k, text))
        self.db.commit()
# --8<-- [end:cache]


@dataclass
class Ledger:
    """One JSON line per call: the cost log every later chapter reads."""
    path: str | None = None
    rows: list[dict] = field(default_factory=list)

    def add(self, **row) -> None:
        self.rows.append(row)
        if self.path:
            with open(self.path, "a") as f:
                f.write(json.dumps(row) + "\n")


@dataclass
class Client:
    model: str = "smart"
    fallback: str | None = "fast"
    retries: int = 3
    cache: Cache | None = None
    ledger: Ledger = field(default_factory=Ledger)
    clock: callable = time.monotonic
    sleep: callable = time.sleep
    rng: random.Random = field(default_factory=lambda: random.Random(0))
    trip_after: int = 3
    cooldown: float = 30.0
    _fails: int = 0
    _open_until: float = -1.0

    # --8<-- [start:breaker]
    def _main_is_open(self) -> bool:
        return self.clock() < self._open_until                  # (1) skip a model that is down

    def _record(self, ok: bool) -> None:
        self._fails = 0 if ok else self._fails + 1
        if self._fails >= self.trip_after:                      # (2) three failures in a row
            self._open_until = self.clock() + self.cooldown     # (3) rest it, then try again
            self._fails = 0
    # --8<-- [end:breaker]

    # --8<-- [start:retry]
    def _call(self, model: str, system: str, user: str, max_tokens: int):
        for attempt in range(self.retries + 1):
            try:
                return llm.complete(model, system, user, max_tokens=max_tokens), attempt + 1
            except Exception as e:
                if not retryable(e) or attempt == self.retries:
                    raise                                        # (1) a bad request never heals
                wait = min(8.0, 0.5 * 2 ** attempt)              # (2) 0.5, 1, 2, 4 ... capped
                wait = self.rng.uniform(0, wait)                 # (3) full jitter
                if getattr(e, "retry_after", None):
                    wait = max(wait, e.retry_after)              # (4) the server knows best
                self.sleep(wait)
    # --8<-- [end:retry]

    # --8<-- [start:complete]
    def complete(self, system: str, user: str, feature: str, max_tokens: int = 400) -> str:
        t0 = self.clock()
        key = Cache.key(self.model, system, user, max_tokens)
        if self.cache and (hit := self.cache.get(key)) is not None:
            self.ledger.add(feature=feature, model=self.model, cached=True, cost=0.0,
                            tokens_in=0, tokens_out=0, attempts=0, secs=self.clock() - t0)
            return hit                                           # (1) free and instant
        model = self.model
        try:
            if self._main_is_open():
                raise ServerError("circuit open")
            reply, attempts = self._call(model, system, user, max_tokens)
            self._record(ok=True)
        except Exception as e:
            if not retryable(e):
                raise
            self._record(ok=False)
            if not self.fallback:
                raise
            model = self.fallback                                # (2) degrade, do not fail
            reply, attempts = self._call(model, system, user, max_tokens)
        usd = reply.cost or cost(model, reply.input_tokens, reply.output_tokens)
        self.ledger.add(feature=feature, model=model, cached=False, cost=usd,  # (3) every call
                        tokens_in=reply.input_tokens, tokens_out=reply.output_tokens,
                        attempts=attempts, secs=self.clock() - t0)
        if self.cache and model == self.model:
            self.cache.put(key, reply.text)                      # (4) cache the main model only
        return reply.text
    # --8<-- [end:complete]

    # --8<-- [start:stream]
    def stream(self, system: str, user: str, feature: str):
        t0, first, parts = self.clock(), None, []
        for piece in llm.stream(self.model, system, user):
            if first is None:
                first = self.clock() - t0                        # (1) time to first token
            parts.append(piece)
            yield piece                                          # (2) show it as it arrives
        text = "".join(parts)
        self.ledger.add(feature=feature, model=self.model, cached=False, attempts=1,
                        cost=cost(self.model, len(system + user) // 4, len(text) // 4),
                        tokens_in=len(system + user) // 4, tokens_out=len(text) // 4,
                        secs=self.clock() - t0, ttft=first)
    # --8<-- [end:stream]
