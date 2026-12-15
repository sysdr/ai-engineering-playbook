"""An append-only audit log where every entry carries the hash of the one
before it. Editing or deleting any past entry breaks every hash after it."""

from __future__ import annotations
import hashlib
import json
import sqlite3


# --8<-- [start:audit]
class Audit:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        db.execute("CREATE TABLE IF NOT EXISTS audit(n INTEGER PRIMARY KEY, at REAL,"
                   " actor TEXT, event TEXT, data TEXT, prev TEXT, hash TEXT)")  # fmt: skip

    def add(self, at: float, actor: str, event: str, data: dict) -> str:
        row = self.db.execute("SELECT hash FROM audit ORDER BY n DESC LIMIT 1").fetchone()
        prev = row[0] if row else "genesis"
        body = json.dumps([at, actor, event, data, prev], sort_keys=True)
        h = hashlib.sha256(body.encode()).hexdigest()  # (1) covers prev too
        self.db.execute(
            "INSERT INTO audit(at, actor, event, data, prev, hash) VALUES (?,?,?,?,?,?)",
            (at, actor, event, json.dumps(data, sort_keys=True), prev, h))  # fmt: skip
        return h

    def verify(self) -> int | None:
        """Return the first entry that does not check out, or None."""
        prev = "genesis"
        rows = self.db.execute("SELECT * FROM audit ORDER BY n")
        for n, at, actor, event, data, p, h in rows:
            body = json.dumps([at, actor, event, json.loads(data), prev], sort_keys=True)
            if p != prev or hashlib.sha256(body.encode()).hexdigest() != h:
                return n  # (2) the chain breaks here
            prev = h
        return None


# --8<-- [end:audit]
