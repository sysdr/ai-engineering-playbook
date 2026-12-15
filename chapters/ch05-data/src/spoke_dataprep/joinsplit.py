"""Join tickets to customers safely, then split them without leaking."""

from __future__ import annotations

import hashlib
import sqlite3

import pandas as pd

from playbook.data import spoke_data


def customers() -> pd.DataFrame:
    con = sqlite3.connect(spoke_data() / "spoke.db")
    return pd.read_sql("SELECT id AS customer_id, club_member, home_store, joined FROM customers", con)


# --8<-- [start:join]
def join_customers(tickets: pd.DataFrame, cust: pd.DataFrame) -> pd.DataFrame:
    cust = cust.astype({"customer_id": "Int64"})
    out = tickets.merge(cust, on="customer_id", how="left",
                        validate="many_to_one",           # (1) fail loudly if a customer repeats
                        indicator=True)
    assert len(out) == len(tickets), "a join must not add or drop tickets"   # (2)
    out["walk_in"] = out["_merge"] == "left_only"         # (3) no account: keep, but say so
    return out.drop(columns="_merge")
# --8<-- [end:join]


# --8<-- [start:split]
def bucket(key: object, salt: str = "spoke-v1") -> float:
    """A stable number in [0, 1) for a key: the same customer always lands in the same set."""
    h = hashlib.sha256(f"{salt}:{key}".encode()).hexdigest()
    return int(h[:8], 16) / 2**32


def split_by_customer(df: pd.DataFrame, test: float = 0.2) -> tuple[pd.DataFrame, pd.DataFrame]:
    key = df["customer_id"].astype("string").fillna("walkin:" + df["ticket_id"].astype(str))
    is_test = key.map(bucket) < test                      # (1) whole customers, not rows
    return df[~is_test], df[is_test]


def split_by_time(df: pd.DataFrame, cutoff: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    return df[df["opened"] < cutoff], df[df["opened"] >= cutoff]   # (2) train on the past only


def shared_customers(a: pd.DataFrame, b: pd.DataFrame) -> int:
    return len(set(a["customer_id"].dropna()) & set(b["customer_id"].dropna()))
# --8<-- [end:split]
