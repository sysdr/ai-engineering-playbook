"""A run tracker in one SQLite file: what MLflow or W&B store, minus the UI.

Every run records its parameters, metrics, the exact data and code it
used, and hashes of what it produced, so any number can be traced back."""

from __future__ import annotations
import hashlib
import json
import sqlite3
import subprocess
import time
import uuid

SCHEMA = """
create table if not exists runs (id text primary key, name text, started real, params text,
  data_hash text, code text, status text);
create table if not exists metrics (run text, key text, step int, value real);
create table if not exists artifacts (run text, name text, sha256 text, bytes int);
"""


def fingerprint(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:12]


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, timeout=5).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


# --8<-- [start:tracker]
class Tracker:
    def __init__(self, path: str = "runs.db"):
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def start(self, name: str, params: dict, data) -> str:
        rid = uuid.uuid4().hex[:8]
        self.db.execute("insert into runs values (?,?,?,?,?,?,?)",
                        (rid, name, time.time(), json.dumps(params),
                         fingerprint(data),  # (1) which data
                         git_commit(), "running"))  # (2) which code
        return rid

    def log(self, run: str, key: str, value: float, step: int = 0):
        self.db.execute("insert into metrics values (?,?,?,?)",
                        (run, key, step, float(value)))

    def artifact(self, run: str, name: str, blob: bytes):
        self.db.execute("insert into artifacts values (?,?,?,?)",
                        (run, name, hashlib.sha256(blob).hexdigest()[:12], len(blob)))  # (3) what it made

    def finish(self, run: str, status: str = "done"):
        self.db.execute("update runs set status=? where id=?", (status, run))
        self.db.commit()
# --8<-- [end:tracker]

    def table(self, key: str) -> list[tuple]:
        return self.db.execute(
            "select r.id, r.name, r.params, r.data_hash, m.value from runs r join metrics m on m.run=r.id "
            "where m.key=? order by m.value desc", (key,)).fetchall()

    def metrics(self, run: str) -> dict[str, float]:
        return dict(self.db.execute("select key, value from metrics where run=?", (run,)).fetchall())
