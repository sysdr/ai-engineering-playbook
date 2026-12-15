"""spoke-dataprep: make the messy export, clean it, join it, split it, and check every step."""

from __future__ import annotations

import argparse
import pathlib

import pandas as pd

from . import clean, joinsplit, messy


def cmd_run(a):
    raw = messy.make(a.seed)
    good, quarantine = clean.clean(raw)
    truth = messy.truth().set_index("ticket_id").loc[good["ticket_id"]]
    exact = (truth["price_usd"].to_numpy() == good["price_usd"].to_numpy()).all() and \
            (pd.to_datetime(truth["opened"]).to_numpy() == good["opened"].to_numpy()).all()
    print(f"export: {len(raw)} rows")
    print(f"clean:  {len(good)} tickets, {good.attrs['duplicates']} duplicate rows dropped, "
          f"{len(quarantine)} quarantined")
    for reason, n in quarantine["reason"].value_counts().items():
        print(f"        quarantine: {n:3d} {reason}")
    print(f"check:  every cleaned price and date matches the source system: {exact}")
    joined = joinsplit.join_customers(good, joinsplit.customers())
    print(f"join:   {len(joined)} rows ({joined['walk_in'].sum()} walk-ins without an account)")
    tr = joined.sample(frac=0.8, random_state=0)
    te = joined.drop(tr.index)
    print(f"split:  random rows      -> {joinsplit.shared_customers(tr, te)} of "
          f"{te['customer_id'].nunique()} test customers also in train")
    tr, te = joinsplit.split_by_customer(joined)
    print(f"        by customer      -> {joinsplit.shared_customers(tr, te)} shared "
          f"({len(tr)} train, {len(te)} test)")
    tr, te = joinsplit.split_by_time(joined, a.cutoff)
    print(f"        by time {a.cutoff} -> {len(tr)} train, {len(te)} test, nothing from the future in train")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    raw.to_csv(out / "export.csv", index=False)
    joined.to_csv(out / "tickets_clean.csv", index=False)
    quarantine.to_csv(out / "quarantine.csv", index=False)
    print(f"files:  {out}/export.csv, tickets_clean.csv, quarantine.csv")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-dataprep")
    sub = p.add_subparsers(required=True)
    r = sub.add_parser("run")
    r.add_argument("--seed", type=int, default=5)
    r.add_argument("--cutoff", default="2026-07-01")
    r.add_argument("--out", default="out/ch05")
    r.set_defaults(fn=cmd_run)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
