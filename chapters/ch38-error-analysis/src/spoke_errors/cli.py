"""`spoke-errors read|review|feedback|agree`: the Chapter 38 lab, offline."""

from __future__ import annotations
import argparse
from .taxonomy import code_note, feedback_coverage, kappa, llm_labeler, saturation, taxonomy, CODES
from .traffic import review_notes, traffic

MISS = {"partial_answer": 0.22, "too_long": 0.12, "wrong_product": 0.08}


def read(n: int = 30):
    """One trace per block, the way a reviewer sees it. Notes are left out on purpose."""
    for t in traffic()[:n]:
        print(f"--- {t.id}  {t.tenant}  {t.channel}  feedback={t.feedback}")
        print(f"Q: {t.question}\nretrieved: {', '.join(t.retrieved)}   tools: {', '.join(t.tools) or '-'}")
        print(f"A: {t.answer}\n")


def review(n: int = 100):
    sample = review_notes(traffic()[:n])
    rows = taxonomy(sample)
    failed = sum(1 for t in sample if set(code_note(t.notes)) - {"uncoded"})
    print(f"read {n} traces; {failed} have at least one failure ({failed / n:.0%})")
    print(f"{'failure mode':18} {'count':>5} {'share':>6} {'harm':>5} {'priority':>8}")
    for code, count, share, sev in rows:
        print(f"{code:18} {count:>5} {share:>6.0%} {sev:>5} {count * sev:>8}")
    harm = sum(r[1] * r[3] for r in rows)
    top3 = sum(r[1] * r[3] for r in rows[:3]) / harm
    print(f"top 3 modes carry {top3:.0%} of the weighted harm")
    curve = saturation(sample)
    full = max(k for k, _ in curve if _ < len(CODES)) + 1 if curve[-1][1] == len(CODES) else None
    print("modes seen after 10/25/50/100 traces:", *[curve[k - 1][1] for k in (10, 25, 50, 100)],
          f"(all {len(CODES)} by trace {full})" if full else "")


def feedback():
    c = feedback_coverage(traffic())
    print(f"{c['traces']} traces, {c['with_feedback']} with any feedback ({c['with_feedback'] / c['traces']:.0%})")
    print(f"{c['failed']} failed; thumbs-down on {c['failed_and_down']} of them "
          f"({c['failed_and_down'] / c['failed']:.0%})")
    print(f"{c['harmful']} harmful failures; {c['harmful_and_down']} thumbs-down, "
          f"{c['harmful_and_up']} thumbs-UP")


def agree():
    week = review_notes(traffic())
    label = llm_labeler(MISS)
    print(f"{'failure mode':18} {'kappa':>6}  verdict")
    for code in CODES:
        human = [code in code_note(t.notes) for t in week]
        model = [label(t, code) for t in week]
        k = kappa(human, model)
        print(f"{code:18} {k:>6.2f}  {'automate' if k >= 0.8 else 'keep a person on it'}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-errors")
    ap.add_argument("cmd", choices=["read", "review", "feedback", "agree"])
    a = ap.parse_args(argv)
    {"read": read, "review": review, "feedback": feedback, "agree": agree}[a.cmd]()
