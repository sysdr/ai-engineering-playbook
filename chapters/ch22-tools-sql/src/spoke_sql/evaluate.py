"""Execution accuracy: the right rows came back, whatever the SQL looks like."""

from __future__ import annotations
import json
from collections import Counter
from playbook.data import spoke_data
from .guard import Blocked, run_guarded


# --8<-- [start:exec]
def same_result(a: list[tuple], b: list[tuple], ordered: bool) -> bool:
    norm = lambda rows: [
        tuple(round(v, 2) if isinstance(v, float) else v for v in r) for r in rows
    ]
    a, b = norm(a), norm(b)
    if ordered:
        return a == b
    return Counter(a) == Counter(b)  # same rows, any order


def execution_accuracy(con, gold_sql: str, predicted_sql: str) -> bool:
    _, want, _ = run_guarded(con, gold_sql)
    try:
        _, got, _ = run_guarded(con, predicted_sql)
    except Blocked:
        return False
    proj = lambda rows: (
        [r[: len(want[0])] for r in rows] if want and rows else rows
    )
    return same_result(want, proj(got), "ORDER BY" in gold_sql.upper())


# --8<-- [end:exec]


def load_sql_questions():
    return [
        json.loads(l)
        for l in (spoke_data() / "evals/sql.jsonl").read_text().splitlines()
        if l.strip()
    ]
