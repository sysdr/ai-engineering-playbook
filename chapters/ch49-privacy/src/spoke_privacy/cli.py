"""`spoke-privacy map|delete`: the Chapter 49 lab, offline."""

from __future__ import annotations
import argparse
import random
from .delete import TRACE_OWNER, by_lineage, by_user_id, identifiers, residual, run, with_scan
from .stores import RETENTION_DAYS, build


def data_map():
    for redact in (False, True):
        recs = build(redact)
        print("redacted at ingestion" if redact else "stored as typed")
        print(f"  {'store':16} {'records':>7} {'raw contact':>11} {'kept for':>9}")
        for store, days in RETENTION_DAYS.items():
            rs = [r for r in recs if r.store == store]
            raw = sum(any(i in r.text for i in identifiers(TRACE_OWNER[r.origin])) for r in rs)
            print(f"  {store:16} {len(rs):>7} {raw:>11} {str(days) + ' d' if days else 'forever':>9}")


def delete():
    users = random.Random(49).sample(sorted(set(TRACE_OWNER.values())), 25)
    recs = build(False)
    print("25 deletion requests; records still about those people (raw contact details):")
    for name, m in [("before", None), ("by user id", by_user_id), ("by lineage", by_lineage),
                    ("lineage + scan", with_scan)]:  # fmt: skip
        left = residual(run(m, recs, users) if m else recs, users)
        total = sum(v[0] for v in left.values())
        print(f"  {name:15} {total:>4}  " + ", ".join(f"{s} {a} ({b})" for s, (a, b) in left.items()))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-privacy")
    ap.add_argument("cmd", choices=["map", "delete"])
    a = ap.parse_args(argv)
    {"map": data_map, "delete": delete}[a.cmd]()
