"""From users to requests, tokens, dollars and storage: the numbers every design review starts with."""

from __future__ import annotations

from dataclasses import dataclass, field

PRICES = {"haiku": (0.10, 0.50), "sonnet": (2.00, 10.00)}       # USD per million tokens, Dec 2026
CACHE_READ = 0.10                                               # cached input billed at 10%


@dataclass
class Step:
    name: str
    model: str | None          # None: no model call (retrieval, tools)
    tokens_in: int = 0
    tokens_out: int = 0
    cached_share: float = 0.0  # share of input that is a cached prefix
    secs_p95: float = 0.0


@dataclass
class Traffic:
    users: int = 1_000_000                  # monthly active
    chats_per_user: float = 0.6             # per month
    messages_per_chat: float = 4.0
    peak_factor: float = 5.0                # busiest minute vs the monthly average
    answer_cache_hits: float = 0.25         # exact-match cache (Chapter 12)
    steps: list[Step] = field(default_factory=lambda: [
        Step("route", "haiku", 450, 5, 0.8, 0.4),
        Step("retrieve", None, secs_p95=0.15),
        Step("answer", "sonnet", 3200, 220, 0.5, 2.8),
        Step("check", "haiku", 600, 10, 0.7, 0.4)])


# --8<-- [start:load]
def load(t: Traffic) -> dict:
    messages = t.users * t.chats_per_user * t.messages_per_chat      # (1) per month
    avg_rps = messages / (30 * 24 * 3600)
    peak_rps = avg_rps * t.peak_factor                                # (2) size for the peak
    live = 1 - t.answer_cache_hits
    cost, tpm = 0.0, {}
    for s in t.steps:
        if not s.model:
            continue
        p_in, p_out = PRICES[s.model]
        fresh = s.tokens_in * (1 - s.cached_share)
        per_call = (fresh * p_in + s.tokens_in * s.cached_share * p_in * CACHE_READ
                    + s.tokens_out * p_out) / 1e6                     # (3) cache reads are cheap
        cost += per_call * messages * live
        per_min = (s.tokens_in + s.tokens_out) * peak_rps * live * 60
        tpm[s.model] = tpm.get(s.model, 0) + per_min
    p95 = sum(s.secs_p95 for s in t.steps)                            # (4) a pessimistic chain
    return {"messages": messages, "avg_rps": avg_rps, "peak_rps": peak_rps,
            "cost_month": cost, "cost_per_message": cost / messages,
            "peak_tpm": tpm, "p95": p95}
# --8<-- [end:load]


def index_gb(articles: int = 4000, chunks_per_article: int = 12, dims: int = 1024,
             bytes_per_dim: int = 4, overhead: float = 1.5) -> float:
    """Vector index size: vectors plus graph links and metadata (the overhead factor)."""
    return articles * chunks_per_article * dims * bytes_per_dim * overhead / 1e9
