"""Questions you ask of traces: where does time go, what fails, what to keep."""

from __future__ import annotations
import collections
import random
from opentelemetry.trace import StatusCode


def by_trace(spans) -> dict[int, list]:
    out = collections.defaultdict(list)
    for s in spans:
        out[s.context.trace_id].append(s)
    return out


def ms(s) -> float:
    return (s.end_time - s.start_time) / 1e6


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def latency_table(spans) -> list[tuple]:
    groups = collections.defaultdict(list)
    for s in spans:
        groups[s.name].append(s)
    rows = []
    for name, ss in groups.items():
        d = [ms(s) for s in ss]
        err = sum(s.status.status_code == StatusCode.ERROR for s in ss)
        rows.append((name, len(ss), pct(d, 0.5), pct(d, 0.95), err))
    return sorted(rows, key=lambda r: -r[3])


def tree(spans) -> str:
    """One trace as an indented timeline, the view every tracing UI shows."""
    root = next(s for s in spans if s.parent is None)
    kids = collections.defaultdict(list)
    for s in spans:
        if s.parent is not None:
            kids[s.parent.span_id].append(s)
    lines = []

    def walk(s, depth):
        a = s.attributes
        extra = ""
        if "gen_ai.usage.input_tokens" in a:
            extra = f"  in {a['gen_ai.usage.input_tokens']} / out {a['gen_ai.usage.output_tokens']} tokens"
        if s.status.status_code == StatusCode.ERROR:
            extra += f"  ERROR {s.status.description}"
        start = (s.start_time - root.start_time) / 1e6
        lines.append(f"{start:>7.0f} ms {'  ' * depth}{s.name:<{34 - 2 * depth}} {ms(s):>6.0f} ms{extra}")
        for k in sorted(kids[s.context.span_id], key=lambda k: k.start_time):
            walk(k, depth + 1)

    walk(root, 0)
    return "\n".join(lines)


# --8<-- [start:sample]
def tail_sample(traces: dict, slow_ms: float, rate: float = 0.1, seed: int = 0) -> set:
    """Decide after the trace is complete: keep every error and every slow
    trace, and a random share of the rest for baselines."""
    rng, keep = random.Random(seed), set()
    for tid, spans in traces.items():
        root = next(s for s in spans if s.parent is None)
        failed = any(s.status.status_code == StatusCode.ERROR for s in spans)
        if failed or ms(root) > slow_ms or rng.random() < rate:
            keep.add(tid)
    return keep


def head_sample(traces: dict, rate: float = 0.1, seed: int = 0) -> set:
    """Decide at the start, before anything is known: a coin flip per trace."""
    rng = random.Random(seed)
    return {tid for tid in traces if rng.random() < rate}
# --8<-- [end:sample]
