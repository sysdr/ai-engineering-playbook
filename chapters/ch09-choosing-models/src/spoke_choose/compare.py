"""Run every case on every model; log quality, cost and latency; choose per task."""

from __future__ import annotations

import statistics
import time
from collections import defaultdict
from contextlib import nullcontext

from playbook import llm

from . import sims, tasks
from .cases import all_cases


# --8<-- [start:harness]
def run(profile: sims.Profile, cases: list[dict], live: bool = False) -> list[dict]:
    rows = []
    backend = nullcontext() if live else llm.use(sims.fake(profile))
    with backend:                                     # (1) same code, real or fake
        for c in cases:
            t0 = time.perf_counter()
            system = tasks.SYSTEM[c["task"]]
            r = llm.complete(profile.model, system, c["input"], max_tokens=1500)
            secs = time.perf_counter() - t0
            if not live:                              # (2) simulated wall time
                secs = profile.ttft + r.output_tokens / profile.tps
            cost = (r.input_tokens * profile.price_in
                    + r.output_tokens * profile.price_out) / 1e6
            rows.append({"model": profile.name, "task": c["task"], "id": c["id"],
                         "ok": tasks.grade(c, r.text),   # (3) from the text alone
                         "cost": r.cost or cost, "secs": secs})
    return rows


def summarize(rows: list[dict]) -> dict:
    out = defaultdict(dict)
    groups = defaultdict(list)
    for r in rows:
        groups[(r["task"], r["model"])].append(r)
    for (task, model), g in groups.items():
        secs = sorted(r["secs"] for r in g)
        out[task][model] = {"acc": sum(r["ok"] for r in g) / len(g),
                            "cost_10k": 10_000 * statistics.mean(  # (4)
                                r["cost"] for r in g),
                            "p95": secs[min(len(secs) - 1, round(0.95 * (len(secs) - 1)))]}
    return out
# --8<-- [end:harness]


# --8<-- [start:choose]
# (1) per task: minimum accuracy, maximum p95 seconds
BARS = {"triage": (0.90, 2.0), "reply": (0.90, 4.0), "refund": (0.95, 30.0)}


def choose(summary: dict, bars: dict = BARS) -> dict:
    picks = {}
    for task, by_model in summary.items():
        acc_bar, p95_bar = bars[task]
        ok = [(m["cost_10k"], name) for name, m in by_model.items()
              if m["acc"] >= acc_bar and m["p95"] <= p95_bar]        # (2) meets both bars
        picks[task] = min(ok)[1] if ok else None                     # (3) then the cheapest
    return picks
# --8<-- [end:choose]


def wilson_low(k: int, n: int, z: float = 1.96) -> float:
    """Lower end of a 95% interval for k right out of n: how good it might really be."""
    if n == 0:
        return 0.0
    p = k / n
    centre = p + z * z / (2 * n)
    spread = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return (centre - spread) / (1 + z * z / n)


def compare(live: bool = False) -> tuple[dict, dict]:
    cases = all_cases()
    rows = [r for p in sims.PROFILES for r in run(p, cases, live)]
    s = summarize(rows)
    return s, choose(s)
