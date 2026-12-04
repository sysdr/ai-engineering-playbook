"""`spoke-gate judge|compare`: the Chapter 39 lab, offline."""

from __future__ import annotations
import argparse
from spoke_errors.taxonomy import kappa
from .evals import calibrate, corrected, gate, run
from .golden import CRITICAL, load


def labeled(rubric: str, rounds: int = 6) -> list[tuple[bool, bool]]:
    """A person labels the judge-criterion cases once; the judge labels the same answers."""
    cases = [c for c in load() if c["judge"]]
    pairs = []
    for i, v in enumerate(("v4", "v5", "v6")):
        for seed in range(rounds):
            pairs += [(r.truth, r.judged) for r in run(cases, v, rubric, 1000 + 10 * i + seed)]
    return pairs


def judge_report():
    print(f"{'rubric':28} {'agree':>6} {'kappa':>6} {'TPR':>5} {'TNR':>5}")
    for rubric, name in [("v1", "v1: helpfulness 1-5, pass>=4"), ("v2", "v2: one yes/no question")]:
        pairs = labeled(rubric)
        tpr, tnr = calibrate(pairs)
        agree = sum(h == j for h, j in pairs) / len(pairs)
        k = kappa([h for h, _ in pairs], [j for _, j in pairs])
        print(f"{name:28} {agree:>6.0%} {k:>6.2f} {tpr:>5.2f} {tnr:>5.2f}   ({len(pairs)} labels, {sum(not h for h, _ in pairs)} fails)")


def summary(results, tpr, tnr):
    checks = [ok for r in results for ok in r.checks.values()]
    crit = [r.passed for r in results if r.case["mode"] in CRITICAL]
    judged = [r.judged for r in results if r.judged is not None]
    raw = sum(judged) / len(judged)
    return (f"{sum(checks)}/{len(checks)}", f"{sum(crit)}/{len(crit)}", f"{raw:.0%}",
            f"{corrected(raw, tpr, tnr):.0%}", f"{sum(r.passed for r in results)}/{len(results)}")


def compare():
    cases = load()
    tpr, tnr = calibrate(labeled("v2"))
    res = {v: run(cases, v, trials=5) for v in ("v4", "v5", "v6")}
    v1 = {v: run(cases, v, "v1", trials=5) for v in res}
    print(f"{len(cases)} golden cases x 5 trials; judge v2 calibrated at TPR {tpr:.2f}, TNR {tnr:.2f}")
    print(f"{'version':8} {'checks':>8} {'critical':>9} {'judge v1':>9} {'judge v2':>9} {'corrected':>10} {'cases':>7}")
    for v, r in res.items():
        c, crit, raw, corr, cases_ok = summary(r, tpr, tnr)
        j1 = [x.judged for x in v1[v] if x.judged is not None]
        print(f"{v:8} {c:>8} {crit:>9} {sum(j1) / len(j1):>9.0%} {raw:>9} {corr:>10} {cases_ok:>7}")
    for base, cand in [("v4", "v5"), ("v5", "v6")]:
        reasons = gate(res[base], res[cand])
        print(f"\ngate {base} -> {cand}: {'SHIP' if not reasons else 'BLOCK'}")
        for why in reasons:
            print("  " + why)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-gate")
    ap.add_argument("cmd", choices=["judge", "compare"])
    a = ap.parse_args(argv)
    {"judge": judge_report, "compare": compare}[a.cmd]()
