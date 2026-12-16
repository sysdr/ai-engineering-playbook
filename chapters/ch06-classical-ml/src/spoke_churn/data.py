"""A customer history with a known cause of churn.

The shop's database has 400 customers whose orders were drawn at random, which is too few
and too patternless to learn from. This module simulates 6,000 customers with the same kind
of columns and a churn rule we choose, so the lab can check that a model recovers it.
Two snapshots six months apart give a time split: train on the older, test on the newer."""

from __future__ import annotations

import numpy as np
import pandas as pd

FEATURES = ["days_since_order", "orders_12m", "spend_12m", "club_member", "tickets_90d",
            "late_deliveries", "online_share", "home_store"]


def snapshot(n: int, seed: int, drift: float = 0.0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    club = rng.random(n) < 0.35
    orders = rng.poisson(np.where(club, 4.0, 2.0))
    days = np.minimum(rng.exponential(np.where(orders > 0, 60, 200)), 365).round()
    spend = (orders * rng.gamma(2.0, 90, n)).round(2)
    tickets = rng.poisson(0.4 + 0.15 * (orders > 3), n)
    late = rng.binomial(np.maximum(orders, 0), 0.08 + drift)
    online = np.clip(rng.beta(2, 2, n) + drift, 0, 1).round(2)
    store = rng.choice(["Portland", "Bend", "Eugene"], n, p=[0.45, 0.25, 0.30])
    # the rule we hide: lapsing grows with time since last order and late deliveries,
    # and falls with club membership and recent orders
    z = (-2.6 + 0.012 * days - 0.9 * club - 0.25 * np.minimum(orders, 8) + 0.7 * late
         + 0.3 * (tickets >= 2) + (store == "Bend") * 0.3)
    churned = rng.random(n) < 1 / (1 + np.exp(-z))
    df = pd.DataFrame({"customer_id": np.arange(n) + seed * 100_000, "days_since_order": days,
                       "orders_12m": orders, "spend_12m": spend, "club_member": club.astype(int),
                       "tickets_90d": tickets, "late_deliveries": late, "online_share": online,
                       "home_store": store, "churned": churned.astype(int)})
    # a column that is only filled in after a customer leaves: the classic leak
    df["closed_account_ticket"] = (churned & (rng.random(n) < 0.6)).astype(int)
    return df


def train_test() -> tuple[pd.DataFrame, pd.DataFrame]:
    return snapshot(6000, seed=1), snapshot(3000, seed=2, drift=0.03)
