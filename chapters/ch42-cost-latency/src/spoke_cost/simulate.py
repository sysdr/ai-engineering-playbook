"""Run a week of Spoke traffic through a request shape; count dollars,
milliseconds and passes."""

from __future__ import annotations
import random
from spoke_errors.traffic import traffic
from .model import EASY, QUALITY, RECALL, Call, Shape


# --8<-- [start:route]
def route(intent: str, rng: random.Random) -> str:
    """A classifier on the fast model picks the model for the conversation.
    Its threshold is set so that when unsure it says 'hard': sending an easy
    question to the smart model costs cents, the other mistake costs a customer."""
    if intent in EASY:
        return "smart" if rng.random() < 0.10 else "fast"  # (1) unsure: pay more
    return "fast" if rng.random() < 0.01 else "smart"


def calls_for(t, shape: Shape, rng: random.Random) -> tuple[list[Call], str]:
    out, model = [], shape.model
    if shape.route:
        out.append(Call("fast", 350, 4))  # (2) the router itself costs a call
        model = route(t.intent, rng)
    context = shape.system + shape.tool_schemas + shape.chunks * shape.chunk_tokens
    history = 40  # the question
    for step in range(len(t.tools) + 1):  # one model turn per tool call, then the answer
        last = step == len(t.tools)
        out_tokens = min(shape.max_output, rng.randint(140, 260)) if last else 30
        out.append(Call(model, context + history, out_tokens))
        history += out_tokens + 120  # (3) every tool result rides along next turn
    return out, model
# --8<-- [end:route]


def week(shape: Shape, n: int = 1000, seed: int = 42) -> dict:
    rng, qrng, lrng = random.Random(seed), random.Random(seed + 1), random.Random(seed + 2)
    usd, firsts, totals, passed = 0.0, [], [], []
    for t in traffic(n):
        calls, model = calls_for(t, shape, rng)
        usd += sum(c.usd for c in calls)
        ms = [c.ms(lrng) for c in calls]
        tool_ms = 300 * len(t.tools)
        firsts.append(sum(m[1] for m in ms[:-1]) + tool_ms + ms[-1][0])  # streaming: first words
        totals.append(sum(m[1] for m in ms) + tool_ms)
        diff = "easy" if t.intent in EASY else "hard"
        p = QUALITY[(model, diff)] * RECALL.get(shape.chunks, 1.0)
        passed.append(qrng.random() < p)  # same draws for every shape
    firsts.sort()
    totals.sort()
    return {"usd_per_1k": usd * 1000 / n, "first_p50": firsts[n // 2], "p50": totals[n // 2],
            "p95": totals[int(n * 0.95)], "pass": sum(passed) / n, "passed": passed}  # fmt: skip


def diff_ci(a: list[bool], b: list[bool], n: int = 2000, seed: int = 0) -> tuple[float, float]:
    rng, k = random.Random(seed), len(a)
    d = sorted(sum(b[i] - a[i] for i in (rng.randrange(k) for _ in range(k))) / k for _ in range(n))
    return d[int(0.025 * n)], d[int(0.975 * n)]


LEVERS = [
    ("baseline: smart model, 8 chunks", Shape()),
    ("+ retrieve 4 chunks, not 8", Shape(chunks=4)),
    ("+ send only the 4 tools in use", Shape(chunks=4, tool_schemas=620)),
    ("+ cap replies at 120 tokens", Shape(chunks=4, tool_schemas=620, max_output=120)),
    ("+ route easy questions to fast", Shape(chunks=4, tool_schemas=620, max_output=120, route=True)),
    ("(too far) everything on fast", Shape(chunks=4, tool_schemas=620, max_output=120, model="fast")),
    ("(too far) 1 chunk", Shape(chunks=1, tool_schemas=620, max_output=120, route=True)),
]
