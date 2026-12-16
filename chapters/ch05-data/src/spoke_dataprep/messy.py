"""Make the export a real helpdesk would hand you: the same facts, damaged in the usual ways.

Every kind of damage here is one we have seen in real exports. The clean rows come from
spoke.db, so the cleaner's output can be checked against the truth."""

from __future__ import annotations

import random
import sqlite3

import pandas as pd

from playbook.data import spoke_data

NOTES = {
    "Basic tune-up": ["Gears skipping a bit, wants a tune-up", "Annual tune-up before summer"],
    "Full tune-up": ["Full service please, ridden all winter", "Shifting and brakes both feel off"],
    "Complete overhaul": ["Strip and rebuild, bearings gritty", "Old frame, wants everything redone"],
    "Flat repair": ["Rear flat again", "Puncture on front tire"],
    "Wheel true": ["Wheel rubs the brake pad", "Rim wobbles after a pothole"],
    "Hydraulic brake bleed": ["Brake lever goes to the bar", "Spongy front brake"],
    "E-bike diagnostic": ["Battery shows error 21", "Motor cuts out on hills"],
}


def truth() -> pd.DataFrame:
    con = sqlite3.connect(spoke_data() / "spoke.db")
    return pd.read_sql("SELECT id AS ticket_id, customer_id, store_id, service, price_usd, opened, closed "
                       "FROM service_tickets ORDER BY id", con)


def make(seed: int = 5) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for r in truth().itertuples(index=False):
        d = r._asdict()
        d["note"] = rng.choice(NOTES[d["service"]])
        roll = rng.random()
        if roll < 0.10:
            d["service"] = rng.choice([d["service"].upper(), " " + d["service"].lower() + " "])
        elif roll < 0.18:
            y, m, day = d["opened"].split("-")
            d["opened"] = f"{m}/{day}/{y}"                     # US format from one store's system
        elif roll < 0.24:
            d["price_usd"] = f"${d['price_usd']:,.2f}"         # currency text instead of a number
        elif roll < 0.27:
            d["customer_id"] = None                          # walk-in with no account
        elif roll < 0.29:
            d["price_usd"] = d["price_usd"] * 100            # cents typed into a dollars field
        elif roll < 0.30:
            d["closed"] = "2019-01-01"                       # closed before it was opened
        rows.append(d)
        if rng.random() < 0.05:
            rows.append(dict(d))                             # exported twice
    rng.shuffle(rows)
    return pd.DataFrame(rows)
