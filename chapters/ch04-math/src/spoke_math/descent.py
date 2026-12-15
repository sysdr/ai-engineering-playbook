"""Gradient descent on a real question: how much does each extra order add to what a customer spends?"""

from __future__ import annotations

import sqlite3

import numpy as np

from playbook.data import spoke_data


def spend_by_orders() -> tuple[np.ndarray, np.ndarray]:
    con = sqlite3.connect(spoke_data() / "spoke.db")
    rows = con.execute("""
        SELECT o.customer_id, COUNT(DISTINCT o.id), SUM(i.qty * i.unit_price_usd)
        FROM orders o JOIN order_items i ON i.order_id = o.id
        WHERE o.status != 'cancelled' GROUP BY o.customer_id""").fetchall()
    x = np.array([r[1] for r in rows], dtype=float)
    y = np.array([r[2] for r in rows], dtype=float)
    return x, y


# --8<-- [start:gd]
def fit_line(x: np.ndarray, y: np.ndarray, lr: float = 0.01, steps: int = 2000):
    """Find w, b that minimize the mean squared error of y ≈ w*x + b."""
    xs = (x - x.mean()) / x.std()            # (1) scale x, or one learning rate cannot suit both
    w, b, history = 0.0, 0.0, []
    for _ in range(steps):
        err = (w * xs + b) - y
        with np.errstate(over="ignore"):
            loss = (err ** 2).mean()
        history.append(loss)
        if not loss < 1e30:
            break                             # (2) the learning rate was too big
        dw = 2 * (err * xs).mean()            # (3) slope of the loss with respect to w
        db = 2 * err.mean()
        w, b = w - lr * dw, b - lr * db       # (4) a small step downhill
    w_raw = w / x.std()                       # back to dollars per order
    return w_raw, b - w_raw * x.mean(), history
# --8<-- [end:gd]


def closed_form(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    A = np.stack([x, np.ones_like(x)], axis=1)
    (w, b), *_ = np.linalg.lstsq(A, y, rcond=None)
    return float(w), float(b)
