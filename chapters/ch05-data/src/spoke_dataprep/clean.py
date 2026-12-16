"""Clean the export. Fix what has one right answer; quarantine what needs a person."""

from __future__ import annotations

import pandas as pd

SERVICES = ["Basic tune-up", "Full tune-up", "Complete overhaul", "Flat repair", "Wheel true",
            "Hydraulic brake bleed", "E-bike diagnostic"]


def parse_dates(s: pd.Series) -> pd.Series:
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    us = pd.to_datetime(s, format="%m/%d/%Y", errors="coerce")
    return iso.fillna(us)                         # unparseable stays NaT and is quarantined


# --8<-- [start:clean]
def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = raw.copy()
    n0 = len(df)
    df = df.drop_duplicates(subset="ticket_id", keep="first")            # (1) one row per ticket
    df.attrs["duplicates"] = n0 - len(df)
    canon = {s.lower(): s for s in SERVICES}
    df["service"] = df["service"].str.strip().str.lower().map(canon)     # (2) unknown -> NaN
    df["price_usd"] = pd.to_numeric(df["price_usd"].astype(str)
                                    .str.replace(r"[$,]", "", regex=True), errors="coerce")
    df["opened"], df["closed"] = parse_dates(df["opened"]), parse_dates(df["closed"])
    df["customer_id"] = df["customer_id"].astype("Int64")                # (3) missing stays missing
    typical = df.groupby("service")["price_usd"].transform("median")
    reasons = pd.Series("", index=df.index)
    reasons[df["service"].isna()] += "unknown service; "
    reasons[df["price_usd"].isna()] += "price not a number; "
    reasons[df["price_usd"] > 10 * typical] += "price 10x typical (cents?); "   # (4) ask, don't guess
    reasons[df["opened"].isna()] += "bad opened date; "
    reasons[df["closed"] < df["opened"]] += "closed before opened; "
    bad = reasons != ""
    quarantine = df[bad].assign(reason=reasons[bad].str.rstrip("; "))
    return df[~bad].sort_values("ticket_id").reset_index(drop=True), quarantine
# --8<-- [end:clean]
