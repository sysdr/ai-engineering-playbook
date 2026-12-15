"""Where one customer's words end up. A week of Spoke traffic (Ch. 38) is
copied into every store Part V built: traces, review notes, the answer
cache, a search index of past tickets, the eval set, and one CSV an analyst
exported to a notebook last month."""

from __future__ import annotations
import hashlib
import random
from dataclasses import dataclass
from spoke_errors.traffic import review_notes, traffic
from spoke_guards.pii import redact

RETENTION_DAYS = {"traces": 30, "review notes": 90, "answer cache": 1, "ticket index": 365,
                  "eval set": None, "notebook export": None}  # None: kept until someone deletes it  # fmt: skip


@dataclass
class Record:
    store: str
    text: str
    user: str | None = None  # who it is about, if the store keeps it
    source: str | None = None  # the trace it came from, if the store keeps it
    origin: str = ""  # ground truth for the book's checks; no real store has this


def contact(user: str) -> str:
    n = int(user[1:])
    return [f"my email is {user}.rider@example.com", f"call me on +91 98{n:03d} 4{n:04d}",
            f"card 4111 1111 1111 1111 ends in my name {user}"][n % 3]  # fmt: skip


def subject_id(user: str, salt: str = "spoke-2026") -> str:
    return hashlib.sha256(f"{salt}:{user}".encode()).hexdigest()[:12]


# --8<-- [start:ingest]
def build(redact_at_ingest: bool, lineage: bool = True, seed: int = 49) -> list[Record]:
    rng, out = random.Random(seed), []
    traces = review_notes(traffic(n=1000, seed=38))
    for t in traces:
        msg = t.question + (f" ({contact(t.user)})" if rng.random() < 0.3 else "")
        if redact_at_ingest:
            msg = redact(msg)  # (1) before the first write, so no copy has the raw value
        src = t.id if lineage else None  # (2) every derived record keeps its source
        def add(store, text, user=None, src=src, origin=t.id):
            out.append(Record(store, text, user, src, origin))
        add("traces", msg, t.user)
        if t.notes:
            add("review notes", f"{t.notes} | customer said: {msg}")
        if rng.random() < 0.2 and "(" not in msg:  # Ch. 43 skips personal questions
            add("answer cache", t.question)
        if "handoff_to_human" in t.tools:
            add("ticket index", msg)
        if t.truth and rng.random() < 0.06:
            add("eval set", msg)
        if rng.random() < 0.2:  # an analyst's export: no ids survive a CSV
            out.append(Record("notebook export", msg, origin=t.id))
    return out
# --8<-- [end:ingest]
