"""What a conversation costs and how long it takes, from its parts.

Prices are list prices per million tokens, checked December 2026. They change
often: keep them in one table, dated, and re-check before you quote them.
"""

from __future__ import annotations
import random
from dataclasses import dataclass, replace

# --8<-- [start:prices]
PRICES = {  # USD per 1M tokens (input, output), December 2026
    "fast": (0.10, 0.50),  # Claude Haiku 5.5, prompts up to 100K tokens
    "smart": (2.00, 10.00),  # Claude Sonnet 5.5
}
SPEED = {  # time to first token (ms) and output tokens per second, measured
    "fast": (280, 190),
    "smart": (620, 85),
}


@dataclass(frozen=True)
class Call:
    model: str
    input_tokens: int
    output_tokens: int

    @property
    def usd(self) -> float:
        pin, pout = PRICES[self.model]
        return (self.input_tokens * pin + self.output_tokens * pout) / 1e6

    def ms(self, rng: random.Random) -> tuple[float, float]:
        """(time to first token, total time), with real-world jitter."""
        ttft, tps = SPEED[self.model]
        first = ttft * rng.lognormvariate(0, 0.25) + self.input_tokens / 40  # prefill
        return first, first + 1000 * self.output_tokens / (tps * rng.uniform(0.8, 1.1))
# --8<-- [end:prices]


@dataclass(frozen=True)
class Shape:
    """How Spoke builds each request; every cost lever changes one field."""
    system: int = 900  # system prompt tokens
    tool_schemas: int = 1400  # all 9 tool schemas, every call
    chunks: int = 8  # help-center chunks retrieved
    chunk_tokens: int = 380
    max_output: int = 220  # typical reply length without a cap
    route: bool = False  # cheap model for easy questions
    model: str = "smart"

    def but(self, **kw) -> "Shape":
        return replace(self, **kw)


EASY = {"order_status", "shipping", "account", "return_policy"}
QUALITY = {  # chance a conversation passes the golden checks, by model and difficulty
    ("smart", "easy"): 0.95, ("smart", "hard"): 0.90,
    ("fast", "easy"): 0.95, ("fast", "hard"): 0.74,
}  # fmt: skip
# Too few chunks starves retrieval: below 4, the right passage is sometimes missing.
RECALL = {1: 0.80, 2: 0.90, 3: 0.96, 4: 1.0, 5: 1.0, 8: 1.0}
