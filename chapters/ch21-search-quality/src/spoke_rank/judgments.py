"""Graded judgment lists and the click data you might be tempted to use instead."""

from __future__ import annotations
import numpy as np
from spoke_embed.corpus import load_questions

GRADES = {"perfect": 3, "good": 2, "related": 1, "bad": 0}


def judgment_list() -> dict[str, dict[str, int]]:
    """Gold articles are 'perfect'; articles a support agent would also link are 'related'."""
    out = {}
    for q in load_questions():
        g = {d: 1 for d in q.get("related", [])}
        g.update({d: 3 for d in q["gold"]})
        out[q["id"]] = g
    return out


# --8<-- [start:clicks]
def simulate_clicks(
    true_rel: np.ndarray, n_sessions: int, eta: float = 1.0, seed: int = 0
):
    """Users only click what they look at, and they look at the top far more.
    P(examine rank r) = 1 / r**eta;  P(click | examined) = relevance."""
    rng = np.random.default_rng(seed)
    ranks = np.arange(1, len(true_rel) + 1)
    examine = 1 / ranks**eta
    clicks = rng.random((n_sessions, len(true_rel))) < examine * true_rel
    return clicks.sum(axis=0), examine


def ipw_relevance(
    clicks: np.ndarray, examine: np.ndarray, n_sessions: int
) -> np.ndarray:
    """Inverse propensity weighting: rare looks make a click count more."""
    return clicks / (examine * n_sessions)


# --8<-- [end:clicks]
