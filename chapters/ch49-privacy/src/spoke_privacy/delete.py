"""A deletion request: "delete everything you have about me". Three ways to
answer it, checked against where the data really is."""

from __future__ import annotations
import re
from spoke_errors.traffic import traffic
from .stores import Record, contact

TRACE_OWNER = {t.id: t.user for t in traffic(n=1000, seed=38)}


def identifiers(user: str) -> list[str]:
    return [m.group() for m in re.finditer(r"\S+@\S+\.com|\+91 [\d ]+\d", contact(user))]


# --8<-- [start:delete]
def by_user_id(records, user):
    return [r for r in records if r.user != user]


def by_lineage(records, user):
    mine = {r.source for r in records if r.user == user}  # (1) the user's traces...
    return [r for r in records if r.user != user and r.source not in mine]  # (2) ...and copies


def with_scan(records, user):
    kept = by_lineage(records, user)
    ids = identifiers(user)
    return [r for r in kept if not any(i in r.text for i in ids)]  # (3) copies without ids
# --8<-- [end:delete]


def residual(records: list[Record], users: list[str]) -> dict[str, tuple[int, int]]:
    """Per store: records still about these users, and how many hold raw contact details."""
    out: dict[str, list[int]] = {}
    for r in records:
        if TRACE_OWNER[r.origin] in users:
            raw = any(i in r.text for u in users for i in identifiers(u))
            c = out.setdefault(r.store, [0, 0])
            c[0] += 1
            c[1] += raw
    return {k: tuple(v) for k, v in out.items()}


def run(method, records, users):
    for u in users:
        records = method(records, u)
    return records
