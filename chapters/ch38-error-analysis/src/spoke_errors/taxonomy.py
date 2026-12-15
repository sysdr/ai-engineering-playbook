"""From free-text notes to a counted failure taxonomy.

Open coding: a person reads traces and writes what went wrong, in their own
words (traffic.review_notes plays that person). Axial coding: group the notes
into a few named failure modes. Then count, weigh and sort.
"""

from __future__ import annotations
import collections
import random
import re
from .traffic import FAILURES, Trace

# --8<-- [start:codes]
CODES = {  # (1) written AFTER reading notes, not before
    "missed_handoff": r"should have gone to a person|needed a human"
                      r"|should escalate|manager",
    "stale_policy": r"30 days|old return|out of date|last year",
    "invented_status": r"never called|made up|not checked|doesn't exist",
    "partial_answer": r"ignored the second|half answered|missed the part|got one",
    "wrong_product": r"wrong bike|wrong model|wrong product|user asked about",
    "needless_handoff": r"handed off a simple|for no reason|sent to a person anyway",
    "too_long": r"too long|wall of text|rambling",
    "format_in_sms": r"sms|formatting broken",
}
SEVERITY = {code: sev for code, (_, _, sev) in FAILURES.items()}  # 3 = harms a customer


def code_note(note: str) -> list[str]:
    found = [c for c, rx in CODES.items() if re.search(rx, note, re.I)]
    return found or (["uncoded"] if note else [])  # (2) leftovers get read again


def taxonomy(traces: list[Trace]) -> list[tuple[str, int, float, int]]:
    counts = collections.Counter(c for t in traces for c in code_note(t.notes))
    total = sum(counts.values())
    rows = [(c, n, n / total, SEVERITY.get(c, 0)) for c, n in counts.items()]
    return sorted(rows, key=lambda r: r[1] * r[3], reverse=True)  # (3) count x harm
# --8<-- [end:codes]


def saturation(traces: list[Trace]) -> list[tuple[int, int]]:
    """How many distinct failure modes you have seen after reading k traces."""
    seen, curve = set(), []
    for k, t in enumerate(traces, 1):
        seen |= set(code_note(t.notes)) - {"uncoded"}
        curve.append((k, len(seen)))
    return curve


def feedback_coverage(traces: list[Trace]) -> dict:
    """What would you learn from thumbs-down alone?"""
    failed = [t for t in traces if t.truth]
    down = [t for t in traces if t.feedback == "down"]
    harmful = [t for t in failed if max(SEVERITY[f] for f in t.truth) == 3]
    return {
        "traces": len(traces),
        "with_feedback": sum(t.feedback is not None for t in traces),
        "failed": len(failed),
        "thumbs_down": len(down),
        "failed_and_down": sum(bool(t.truth) for t in down),
        "harmful": len(harmful),
        "harmful_and_down": sum(t.feedback == "down" for t in harmful),
        "harmful_and_up": sum(t.feedback == "up" for t in harmful),
    }


# --8<-- [start:kappa]
def llm_labeler(miss: dict[str, float], seed: int = 3):
    """Stand-in for a model applying the taxonomy to a trace. Like a real one,
    it is good at some codes and poor at others."""
    rng = random.Random(seed)

    def label(t: Trace, code: str) -> bool:
        if code in t.truth:
            return rng.random() > miss.get(code, 0.04)  # misses some real failures
        return rng.random() < 0.01  # and flags a few clean traces

    return label


def kappa(a: list[bool], b: list[bool]) -> float:
    """Cohen's kappa: agreement beyond what chance alone would give."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)
# --8<-- [end:kappa]
