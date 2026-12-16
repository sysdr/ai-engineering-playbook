"""spoke-product report: the Part VIII capstone. Every check reruns a chapter's code offline."""

from __future__ import annotations

import sys


def checks():
    from spoke_problem.check import candidates, value
    calls = {c.name: value(c)["call"] for c in candidates()}
    yield "72", "the problem we build is positive in the worst case", \
        calls["repair intake"] == "build", f"{sum(v == 'drop' for v in calls.values())} ideas dropped"

    from spoke_spec.run import run
    from spoke_spec.spec import SPEC, lint
    r = run("v2")
    yield "73", "the prototype passes the whole spec", \
        not lint(SPEC) and all(ok == n for ok, n in r.values()), \
        f"{sum(ok for ok, _ in r.values())}/{sum(n for _, n in r.values())} cases"

    from spoke_ux.actions import day
    risk, every = day("risk-based"), day("confirm all")
    yield "74", "risk-based approval beats confirm-all", risk["cost"] < every["cost"], \
        f"${risk['cost']:.0f} vs ${every['cost']:.0f} a day"

    from spoke_pricing.feedback import weeks
    from spoke_pricing.pricing import PLANS, judge
    j = judge(PLANS["per resolved $0.40"])
    w = weeks()
    yield "75", "price above cost for every shop; loop cuts errors", \
        j["losing"] == 0 and w[-1] < w[0], f"margin {j['margin']:.0%}, errors {w[0]:.0%} to {w[-1]:.0%}"

    from .checklist import items
    from .rollout import WEEKS, decide
    ready = all(ok for _, ok in items())
    final = decide(WEEKS[-1])[0]
    paused = sum(decide(x)[0] != "continue" for x in WEEKS)
    yield "76", "checklist ready; rollout reached all shops", ready and final == "continue", \
        f"{paused} pause on the way"


def report() -> bool:
    print("Part VIII capstone: a product shops pay for")
    ok_all = True
    for ch, name, ok, detail in checks():
        ok_all &= bool(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  ch{ch}  {name:52s} {detail}")
    print(f"{'all checks pass' if ok_all else 'some checks fail'}")
    return ok_all


def main():
    sys.exit(0 if report() else 1)
