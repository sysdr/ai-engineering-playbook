"""Three models, one honest scorecard, and a threshold chosen by money rather than by habit."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                             precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data import FEATURES

NUMERIC = [f for f in FEATURES if f != "home_store"]


# --8<-- [start:pipeline]
def models(numeric: list[str] = NUMERIC) -> dict:
    prep = ColumnTransformer([
        ("num", StandardScaler(), numeric),                           # (1) same scale for every number
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["home_store"]),
    ])
    return {
        "always 'stays'": DummyClassifier(strategy="most_frequent"),  # (2) the bar to beat
        "logistic regression": make_pipeline(prep, LogisticRegression(max_iter=1000)),
        "gradient boosting": make_pipeline(prep, HistGradientBoostingClassifier(
            max_iter=200, learning_rate=0.05, random_state=0)),
    }


def fit(model, train: pd.DataFrame, features: list[str] = FEATURES):
    return model.fit(train[features], train["churned"])               # (3) fit on train only
# --8<-- [end:pipeline]


# --8<-- [start:metrics]
def scorecard(model, test: pd.DataFrame, threshold: float = 0.5,
              features: list[str] = FEATURES) -> dict:
    y = test["churned"].to_numpy()
    p = model.predict_proba(test[features])[:, 1]
    pred = p >= threshold
    return {
        "accuracy": accuracy_score(y, pred),                          # (1) flattering when 87% stay
        "precision": precision_score(y, pred, zero_division=0),       # of those flagged, share who leave
        "recall": recall_score(y, pred),                              # of those who leave, share flagged
        "roc_auc": roc_auc_score(y, p) if p.std() else 0.5,           # (2) ranking quality, any threshold
        "pr_auc": average_precision_score(y, p),                      # ranking quality for the rare class
        "brier": brier_score_loss(y, p),                              # (3) are the probabilities honest?
    }
# --8<-- [end:metrics]


# --8<-- [start:threshold]
def best_threshold(model, test: pd.DataFrame, offer_cost: float = 15.0,
                   customer_value: float = 180.0, offer_works: float = 0.3):
    """Send a retention offer to everyone above the threshold. Pick the threshold that earns most."""
    y = test["churned"].to_numpy()
    p = model.predict_proba(test[FEATURES])[:, 1]
    rows = []
    for t in np.arange(0.05, 0.95, 0.05):
        sent = p >= t
        saved = (sent & (y == 1)).sum() * offer_works * customer_value   # (1) only leavers can be saved
        rows.append((round(float(t), 2), int(sent.sum()), saved - sent.sum() * offer_cost))
    return max(rows, key=lambda r: r[2]), rows
# --8<-- [end:threshold]
