"""Provider prompt caching, simulated with the published rules (Dec 2026,
Claude Sonnet 5.5): a cached prefix must be at least 512 tokens and match
byte for byte; writing costs 1.25x the input price (2x for a 1-hour TTL),
reading costs 0.05x; each hit refreshes the TTL."""

from __future__ import annotations
import hashlib
import random

PRICE_IN = 2.00 / 1e6  # Sonnet 5.5 input, USD per token
WRITE = {300: 1.25, 3600: 2.0}
READ = 0.05
MIN_PREFIX = 512


# --8<-- [start:prefix]
class PromptCache:
    def __init__(self, ttl_s: int = 300):
        self.ttl, self.entries = ttl_s, {}  # prefix hash -> expiry time
        self.usd = self.read_tokens = self.write_tokens = self.plain_tokens = 0

    def request(self, blocks: list[tuple[str, int]], now: float, breakpoint: int) -> None:
        """blocks: (text, tokens) in prompt order; the cache marker sits
        after block `breakpoint`. Only that exact prefix can be reused."""
        prefix, rest = blocks[: breakpoint + 1], blocks[breakpoint + 1 :]
        size = sum(n for _, n in prefix)
        key = hashlib.sha256("".join(t for t, _ in prefix).encode()).hexdigest()
        tail = sum(n for _, n in rest)
        if size < MIN_PREFIX:  # (1) too short: no caching at all
            self._bill(plain=size + tail)
        elif self.entries.get(key, 0) > now:
            self._bill(read=size, plain=tail)
        else:
            self._bill(write=size, plain=tail)
        if size >= MIN_PREFIX:
            self.entries[key] = now + self.ttl  # (2) a hit refreshes the TTL

    def _bill(self, read=0, write=0, plain=0):
        self.read_tokens += read
        self.write_tokens += write
        self.plain_tokens += plain
        self.usd += PRICE_IN * (READ * read + WRITE[self.ttl] * write + plain)
# --8<-- [end:prefix]

    @property
    def hit_rate(self) -> float:
        cached = self.read_tokens + self.write_tokens
        return self.read_tokens / cached if cached else 0.0


SYSTEM = ("You are Spoke ... (support rules, 900 tokens)", 900)
TOOLS = ("[tool schemas: order_status, search_help, request_refund, handoff_to_human]", 620)


def layouts(t, now: float, turn: int):
    """Two ways to build the same request."""
    stamp = (f"Current time: {now:.0f}. Customer: {t.user}.", 20)
    chunks = (f"[help-center chunks for {t.intent}]", 1520)
    history = (f"[conversation {t.id}, turn {turn}]", 40 + 300 * turn)
    bad = [stamp, SYSTEM, TOOLS, chunks, history]  # (3) changing text first
    good = [SYSTEM, TOOLS, chunks, stamp, history]  # stable first, per-request last
    return {"timestamp first": (bad, 2), "stable first": (good, 1)}


def simulate(traces, per_hour: float, ttl_s: int = 300, seed: int = 43) -> dict:
    rng = random.Random(seed)
    caches = {name: PromptCache(ttl_s) for name in ("none", "timestamp first", "stable first")}
    now = 0.0
    for t in traces:
        now += rng.expovariate(per_hour / 3600)
        for turn in range(len(t.tools) + 1):
            when = now + 8 * turn  # a few seconds between turns of one conversation
            for name, (blocks, bp) in layouts(t, when, turn).items():
                caches[name].request(blocks, when, bp)
            plain = layouts(t, when, turn)["stable first"][0]
            caches["none"]._bill(plain=sum(n for _, n in plain))
    return caches
