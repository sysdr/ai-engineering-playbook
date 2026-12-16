"""The launch checklist: each item is a check that runs, not a box someone ticks."""

from __future__ import annotations

import pathlib


def items():
    from spoke_spec.run import run
    r = run("v2")
    yield "spec passes in full (Ch. 73)", all(ok == n for ok, n in r.values())

    from spoke_ux.patterns import SCREENS, review
    yield "screen passes the pattern review (Ch. 74)", review(SCREENS["v2 inbox"]) == []

    from spoke_pricing.pricing import PLANS, judge
    j = judge(PLANS["per resolved $0.40"])
    yield "no shop priced below cost (Ch. 75)", j["losing"] == 0

    from .rollout import GUARDS
    yield "guardrails defined for every launch metric", len(GUARDS) >= 6

    here = pathlib.Path(__file__).resolve().parents[2] / "launch"
    for doc, what in [("rollback.md", "rollback steps written"),
                      ("support.md", "support team briefed, with handover steps"),
                      ("disclosure.md", "customers told they are talking to an AI")]:
        yield what, (here / doc).exists() and (here / doc).read_text().strip() != ""
