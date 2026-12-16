"""The afternoon check: run the model on real examples, then price each candidate problem."""

from __future__ import annotations

from contextlib import nullcontext
from dataclasses import dataclass

from playbook import llm

from . import sim
from .examples import INTAKE, JOBS

SYSTEM = ("Classify the bike repair request into one job: " + ", ".join(JOBS) +
          ". If you cannot tell, answer: needs a look.")


def run_intake(live: bool = False, model: str = "fast") -> dict:
    right = unsure = wrong = 0
    rows = []
    with nullcontext() if live else llm.use(sim.model()):
        for msg, want in INTAKE:
            got = llm.complete(model, SYSTEM, msg, max_tokens=10).text.strip().lower()
            if got == want or (want == "inspect" and got == "needs a look"):
                right += 1
            elif got == "needs a look":
                unsure += 1
            else:
                wrong += 1
            rows.append((msg, want, got))
    return {"right": right, "unsure": unsure, "wrong": wrong, "rows": rows}


@dataclass
class Candidate:
    name: str
    per_week: float          # how often one shop does this task
    minutes: float           # staff time the AI would save each time it is right
    error_cost: float        # dollars to fix a wrong output, after staff review
    right: int
    unsure: int
    wrong: int               # out of 20 real examples


def wilson_low(k: int, n: int, z: float = 1.96) -> float:
    p = k / n
    c = p + z * z / (2 * n)
    s = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return (c - s) / (1 + z * z / n)


# --8<-- [start:value]
HOURLY = 30.0      # loaded cost of an hour of shop staff time


def value(c: Candidate) -> dict:
    n = c.right + c.unsure + c.wrong
    tasks = c.per_week * 52 / 12
    per_task_saving = c.minutes / 60 * HOURLY

    def net(p_right, p_wrong):
        return tasks * (p_right * per_task_saving - p_wrong * c.error_cost)

    point = net(c.right / n, c.wrong / n)
    low = net(wilson_low(c.right, n), 1 - wilson_low(n - c.wrong, n))   # (1)
    if low > 0 and point >= 100:
        call = "build"
    elif point < 100 and point > 0:
        call = "too small"                                                # (2)
    elif point > 0:
        call = "collect 100 more examples"
    else:
        call = "drop"                                                     # (3)
    return {"tasks": tasks, "net": point, "net_low": low, "call": call}
# --8<-- [end:value]


def candidates(live: bool = False) -> list[Candidate]:
    r = run_intake(live)
    return [
        Candidate("repair intake", 60, 6, 4, r["right"], r["unsure"], r["wrong"]),
        Candidate("review replies", 8, 4, 10, 19, 0, 1),
        Candidate("stock reorder", 3, 25, 120, 11, 3, 6),
        Candidate("bike fit advice", 12, 12, 90, 13, 2, 5),
    ]
