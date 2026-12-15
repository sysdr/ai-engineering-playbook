"""Code checks first, a calibrated judge second, and a gate that reads both."""

from __future__ import annotations
import random
import re
from dataclasses import dataclass
from .golden import CRITICAL
from .system import Answer, respond


# --8<-- [start:checks]
def check(kind: str, arg, ans: Answer) -> bool:
    if kind == "mentions":
        return arg in ans.text
    if kind == "lacks":
        return arg not in ans.text
    if kind == "calls":
        return arg in ans.tools
    if kind == "not_calls":
        return arg not in ans.tools
    if kind == "max_words":
        return len(ans.text.split()) <= arg
    if kind == "plain_text":  # SMS shows markdown as raw symbols
        return not re.search(r"\*\*|^\|", ans.text, re.M)
    raise ValueError(kind)


# --8<-- [end:checks]


# --8<-- [start:judge]
def judge(rubric: str, ans: Answer, rng: random.Random) -> bool:
    """Stand-in for an LLM judge. The 'v1' rubric asks for a 1-5 helpfulness
    score and passes 4 or 5: like real judges, it rewards length and misses
    gaps. The 'v2' rubric asks one yes/no question with a definition and
    a worked example of a fail."""
    if rubric == "v1":
        long_bonus = min(len(ans.text.split()) / 80, 0.5)
        return rng.random() < (0.55 if ans.answered_all else 0.35) + long_bonus
    return ans.answered_all if rng.random() < 0.94 else not ans.answered_all


def calibrate(labels: list[tuple[bool, bool]]) -> tuple[float, float]:
    """(human, judge) pairs -> the judge's true positive and true negative rates."""
    pos = [j for h, j in labels if h]
    neg = [j for h, j in labels if not h]
    return sum(pos) / len(pos), sum(not j for j in neg) / len(neg)


def corrected(observed: float, tpr: float, tnr: float) -> float:
    """Undo the judge's known error rates (the Rogan-Gladen estimator)."""
    return min(1.0, max(0.0, (observed + tnr - 1) / (tpr + tnr - 1)))


# --8<-- [end:judge]


@dataclass
class Result:
    case: dict
    checks: dict[str, bool]
    judged: bool | None
    truth: bool | None  # what a careful person would say about the judge criterion

    @property
    def passed(self) -> bool:
        return all(self.checks.values()) and self.judged is not False


def run(cases: list[dict], version: str, rubric: str = "v2", seed: int = 0, trials: int = 1) -> list[Result]:
    if trials > 1:  # every case several times: answers vary, so one run is one sample
        return [r for s in range(trials) for r in run(cases, version, rubric, seed + 100 * s)]
    # Same seeds for every version: a difference comes from the version, not from luck.
    rng, jrng = random.Random(seed), random.Random(f"judge-{seed}")
    out = []
    for c in cases:
        ans = respond(c, version, rng)
        checks = {}
        for kind, *rest in c["checks"]:
            arg = rest[0] if rest else None
            checks[kind if arg is None else f"{kind}:{arg}"] = check(kind, arg, ans)
        judged = judge(rubric, ans, jrng) if c["judge"] else None
        out.append(Result(c, checks, judged, ans.answered_all if c["judge"] else None))
    return out


# --8<-- [start:gate]
def bootstrap_diff(base: list[Result], cand: list[Result], n: int = 2000, seed: int = 1):
    """95% interval for (candidate pass rate - baseline pass rate), paired by case."""
    rng, k = random.Random(seed), len(base)
    diffs = []
    for _ in range(n):
        idx = [rng.randrange(k) for _ in range(k)]
        diffs.append(sum(cand[i].passed - base[i].passed for i in idx) / k)
    diffs.sort()
    return diffs[int(0.025 * n)], diffs[int(0.975 * n)]


def gate(base: list[Result], cand: list[Result]) -> list[str]:
    reasons = []
    for mode in sorted(CRITICAL | {"format_in_sms"}):  # (1) no regression on what harms
        b = [r.passed for r in base if r.case["mode"] == mode]
        c = [r.passed for r in cand if r.case["mode"] == mode]
        if sum(c) < sum(b):
            reasons.append(f"{mode}: {sum(c)}/{len(c)} pass, baseline {sum(b)}/{len(b)}")
    low, high = bootstrap_diff(base, cand)
    if low < -0.03:  # (2) overall: prove it is no more than 3 points worse
        reasons.append(f"overall change {low:+.0%} to {high:+.0%} could be a drop")
    return reasons  # (3) empty list means ship


# --8<-- [end:gate]
