"""The Part I capstone: every Foundations lab checked in one run, offline."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os

import numpy as np
from sklearn.linear_model import LogisticRegression

from playbook import llm

from . import mlp


def _diary():
    from spoke_diary import diary
    from spoke_diary.personas import persona_backend
    with llm.use(persona_backend()) as fake:
        board = diary.scoreboard(diary.run(["confident", "careful", "terse"]))
    leaked = any("@" in m["content"] for call in fake.calls for m in call)
    return ("Ch 1: checks rank the assistants; no personal data sent",
            board["careful"] == (8, 8) and not leaked, f"careful {board['careful'][0]}/8, leaks: {leaked}")


def _tool():
    from spoke_tool.cli import main
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        codes = (main(["price", "BK-DRIFT-GRX"]), main(["price", "NOPE"]))
        old = os.environ.get("SPOKE_DB")
        os.environ["SPOKE_DB"] = "/nonexistent.db"
        try:
            codes += (main(["price", "X"]),)
        finally:
            os.environ.pop("SPOKE_DB") if old is None else os.environ.__setitem__("SPOKE_DB", old)
    return ("Ch 2: the CLI's exit codes mean something", codes == (0, 1, 2), f"exit codes {codes}")


def _service():
    from spoke_service.cli import load
    from spoke_service.flaky import FlakyModel
    with llm.use(FlakyModel(seed=1)):
        r = asyncio.run(load(60, 8, 24, safe=True, burst=15))
    ok = r["failed"] <= 0.05 * r["accepted"] and r["p95"] < 1.0   # retries leave ~0.2% failing
    return ("Ch 3: the service fails fast and rarely", ok,
            f"{r['failed']} failed of {r['accepted']}, p95 {r['p95']:.2f} s")


def _math():
    from spoke_math import descent
    x, y = descent.spend_by_orders()
    w, _, _ = descent.fit_line(x, y, lr=0.1)
    wc, _ = descent.closed_form(x, y)
    return ("Ch 4: gradient descent finds the exact line", abs(w - wc) < 1e-6 * abs(wc),
            f"${w:,.2f} vs ${wc:,.2f} per order")


def _data():
    import pandas as pd

    from spoke_dataprep import clean, joinsplit, messy
    good, _ = clean.clean(messy.make())
    truth = messy.truth().set_index("ticket_id").loc[good["ticket_id"]]
    exact = bool((truth["price_usd"].to_numpy() == good["price_usd"].to_numpy()).all() and
                 (pd.to_datetime(truth["opened"]).to_numpy() == good["opened"].to_numpy()).all())
    tr, te = joinsplit.split_by_customer(good)
    shared = joinsplit.shared_customers(tr, te)
    return ("Ch 5: clean data matches the source; no customer in both sets", exact and shared == 0,
            f"exact: {exact}, shared customers: {shared}")


def _churn():
    from spoke_churn import data, model
    train, test = data.train_test()
    m = model.fit(model.models()["logistic regression"], train)
    s = model.scorecard(m, test)
    return ("Ch 6: churn model beats the baseline on a later snapshot", s["roc_auc"] > 0.75,
            f"ROC AUC {s['roc_auc']:.3f}, PR AUC {s['pr_auc']:.3f} (baseline 0.132)")


def _digits():
    tr, va, te = mlp.data()
    p, curve = mlp.train(tr, va)
    acc = mlp.loss_acc(p, *te)[1]
    lr = LogisticRegression(max_iter=2000).fit(*tr).score(*te)
    return ("Ch 7: the network reads 95% of held-out digits", acc >= 0.95,
            f"network {acc:.1%} after {len(curve)} epochs; logistic regression {lr:.1%}")


# --8<-- [start:report]
CHECKS = [_diary, _tool, _service, _math, _data, _churn, _digits]


def report() -> list[tuple[str, bool, str]]:
    np.seterr(all="ignore")
    return [check() for check in CHECKS]          # (1) each lab's pass bar, rerun from code
# --8<-- [end:report]
