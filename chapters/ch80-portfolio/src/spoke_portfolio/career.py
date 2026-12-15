"""spoke-career report: the Part IX capstone reruns one check from each chapter."""

from __future__ import annotations

from spoke_design.rubric import score, total
from spoke_design.cli import ANSWERS
from spoke_design.sizing import Load, size
from spoke_hire.cli import POSTINGS
from spoke_hire.mapping import gap_plan, read_posting, readiness
from spoke_takehome.check import checks
from spoke_takehome.evals import evaluate

from .lint import feature, lint
from .manifest import PROJECTS


def rows():
    post = read_posting((POSTINGS / "ai-engineer.txt").read_text())
    plan = gap_plan(post)
    gaps = [s for s, st, _ in plan if st != "proven" and s.endswith("(must)")]
    yield ("ch77", "every must-have gap has a plan",
           all(todo for _, _, todo in plan) and readiness(post) >= 0.5,
           f"{readiness(post):.0%} proven, {len(gaps)} gaps planned")
    s = size(Load())
    got, out_of = total(score((ANSWERS / "strong.md").read_text()))
    yield ("ch78", "design sized and scores full marks", got == out_of and s["cost_month"] < 5000,
           f"{got}/{out_of}, ${s['cost_month']:,.0f} a month")
    r = evaluate()
    ready = all(ok for ok, _ in checks())
    yield ("ch79", "take-home measured and ready to submit", ready and r["cited right"] >= 0.7,
           f"cited right {r['cited right']:.0%}, 7 of 7 ready" if ready else "not ready")
    top = feature(PROJECTS, post["must"])
    yield ("ch80", "three featured projects pass the lint", len(top) == 3 and not any(lint(p) for p in top),
           f"3 featured of {sum(not lint(p) for p in PROJECTS)} ready")


def main():
    print("Part IX capstone: evidence that gets you hired")
    ok = True
    for ch, what, passed, detail in rows():
        ok &= passed
        print(f"  {'PASS' if passed else 'FAIL'}  {ch}  {what:39s} {detail}")
    print("all checks pass" if ok else "some checks fail")
