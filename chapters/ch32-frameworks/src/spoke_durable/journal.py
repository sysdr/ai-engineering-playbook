"""A durable executor in about 60 lines. Every step's result is written to a
journal before the workflow moves on. After a crash you run the same workflow
again with the same run id: finished steps return their saved result instead of
running twice, and the workflow picks up where it stopped.

Temporal, Restate, DBOS and LangGraph's checkpointer all work on this idea."""

from __future__ import annotations
import json
import sqlite3
from contextlib import contextmanager
from typing import Any, Callable


class Crash(RuntimeError):
    """Stands in for a pod eviction, deploy or OOM kill in the demos."""


# --8<-- [start:journal]
class Journal:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS steps(run TEXT, seq INTEGER,"
                        " name TEXT, result TEXT, PRIMARY KEY(run, seq))")  # fmt: skip

    @contextmanager
    def run(self, run_id: str):
        yield Run(self, run_id)


class Run:
    def __init__(self, journal: Journal, run_id: str):
        self.j, self.id, self.seq = journal, run_id, 0
        self.replayed = self.executed = 0

    def step(self, name: str, fn: Callable[[], Any]) -> Any:
        self.seq += 1  # (1) steps are found by order, so code must be deterministic
        row = self.j.db.execute("SELECT name, result FROM steps WHERE run=? AND seq=?",
                                (self.id, self.seq)).fetchone()  # fmt: skip
        if row:
            if row[0] != name:  # (2) the code changed under a running workflow
                raise RuntimeError(f"step {self.seq} was {row[0]!r}, now {name!r}")
            self.replayed += 1
            return json.loads(row[1])
        result = fn()  # (3) a crash here means the step runs again on resume
        self.j.db.execute("INSERT INTO steps VALUES (?, ?, ?, ?)",
                          (self.id, self.seq, name, json.dumps(result)))  # fmt: skip
        self.j.db.commit()
        self.executed += 1
        return result

    def key(self) -> str:
        """An idempotency key for the step about to run: covers gap (3)."""
        return f"{self.id}:{self.seq + 1}"


# --8<-- [end:journal]
