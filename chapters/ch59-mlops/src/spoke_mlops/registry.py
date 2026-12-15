"""A model registry: versions, stages, and a gate that decides promotion.

The gate is code, reviewed like code. A candidate reaches production only
if every check passes, and the registry records which checks ran."""

from __future__ import annotations
import json
import sqlite3
import time

SCHEMA = """
create table if not exists versions (name text, version int, run text, metrics text, stage text,
  note text, at real, primary key (name, version));
"""


class Registry:
    def __init__(self, path: str = "registry.db"):
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def register(self, name: str, run: str, metrics: dict) -> int:
        v = (self.db.execute("select max(version) from versions where name=?", (name,)).fetchone()[0] or 0) + 1
        self.db.execute("insert into versions values (?,?,?,?,?,?,?)",
                        (name, v, run, json.dumps(metrics), "candidate", "", time.time()))
        self.db.commit()
        return v

    def get(self, name: str, version: int) -> dict:
        m = self.db.execute("select metrics from versions where name=? and version=?", (name, version)).fetchone()
        return json.loads(m[0])

    def production(self, name: str) -> int | None:
        r = self.db.execute("select version from versions where name=? and stage='production'", (name,)).fetchone()
        return r[0] if r else None

    def set_stage(self, name: str, version: int, stage: str, note: str = ""):
        if stage == "production":  # only one production version: the old one is archived, not deleted
            self.db.execute("update versions set stage='archived' where name=? and stage='production'", (name,))
        self.db.execute("update versions set stage=?, note=? where name=? and version=?", (stage, note, name, version))
        self.db.commit()

    def history(self, name: str) -> list[tuple]:
        return self.db.execute("select version, stage, note from versions where name=? order by version",
                               (name,)).fetchall()


# --8<-- [start:gate]
GATE = {  # what a new router must show to replace the production one
    "accuracy": lambda new, old: new["accuracy"] >= old["accuracy"] - 0.12,  # (1) small loss allowed...
    "every intent": lambda new, old: all(  # (2)
        n >= o - 0.25 for n, o in zip(new["per_intent"], old["per_intent"])),
    "latency": lambda new, old: new["ms"] <= old["ms"] / 10,  # (3) the reason for the change
}


def promote(reg: Registry, name: str, version: int) -> dict[str, bool]:
    prod = reg.production(name)
    new = reg.get(name, version)
    old = reg.get(name, prod) if prod else None
    checks = {k: f(new, old) for k, f in GATE.items()} if prod else {"first": True}
    if all(checks.values()):
        reg.set_stage(name, version, "production", "passed: " + ", ".join(checks))
    else:
        failed = ", ".join(k for k, ok in checks.items() if not ok)
        reg.set_stage(name, version, "rejected", "failed: " + failed)
    return checks
# --8<-- [end:gate]
