"""Score a tool set with a real model: does the right tool get picked?

Selection accuracy needs a model (run with --live). Offline, the CLI reports
what predicts it: overlapping tools, lint issues and how many tokens the
definitions cost on every request.
"""

from __future__ import annotations
import json
import pathlib

EVALS = pathlib.Path(__file__).resolve().parents[2] / "evals" / "requests.jsonl"


def load_requests() -> list[dict]:
    return [json.loads(l) for l in EVALS.read_text().splitlines() if l.strip()]


def card(name: str, spec) -> str:
    desc, params = spec
    return f"{name.replace('_', ' ')}. {desc} {' '.join(params)}"


def footprint(tools: dict) -> int:
    """Rough tokens the definitions add to every request (4 characters each)."""
    return sum(len(card(n, spec)) for n, spec in tools.items()) // 4


# --8<-- [start:score]
def score(tools: dict, picker, same_job: dict | None = None) -> dict:
    """Selection accuracy on 40 real requests, and how often it was a near tie."""
    rows = []
    for r in load_requests():
        ok_names = {r["tool"]} | (same_job or {}).get(r["tool"], set())
        if same_job is not None:  # sprawl set: any tool doing the same job
            ok_names = same_job.get(r["tool"], set())
        name, margin = picker(r["request"])
        rows.append((name in ok_names, margin < 0.15))
    n = len(rows)
    return {
        "accuracy": sum(ok for ok, _ in rows) / n,
        "coin_toss": sum(close for _, close in rows) / n,  # (1) fragile picks
        "tools": len(tools),
    }


# --8<-- [end:score]
