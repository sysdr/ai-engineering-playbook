"""spoke-lead report: the Part VII capstone. Every check reruns a chapter's code offline."""

from __future__ import annotations


def checks():
    from spoke_arch import load, review
    r = load.load(load.Traffic())
    v1 = review.review(review.V1, r, redaction=False, eu_users=True)
    v2 = review.review(review.v2(), r, redaction=True, eu_users=True)
    yield "64", "v2 design: no review findings at 1M users", not v2, \
        f"v1 had {sum(s == 'blocker' for s, _ in v1)} blockers"

    import pathlib
    import tempfile
    from spoke_platform import fleet, scaffold
    from spoke_platform.lint import lint
    with tempfile.TemporaryDirectory() as d:
        f = lint(scaffold.load(scaffold.new(pathlib.Path(d), "new-feature", "support-ai")))
    s = fleet.scorecard()
    yield "65", "a new feature starts on the golden path", [r for r, _ in f] == ["evals"], \
        f"fleet {s['compliant']}/{s['total']}, {s['hours']} h of gaps"

    from spoke_identity import scenarios
    right = sum(x["right"] for x in scenarios.run("delegated"))
    yield "66", "delegated agent tokens decide 8 of 8 right", right == 8, \
        f"shared key {sum(x['right'] for x in scenarios.run('shared key'))}/8"

    from spoke_govern.classify import classify
    from spoke_govern.register import REGISTER, gaps
    from spoke_govern.systems import SYSTEMS
    g = gaps(REGISTER, SYSTEMS)
    covered = {x.system for x in REGISTER}
    ok = all(n in covered for n, sy in SYSTEMS.items() if classify(sy)[0] != "minimal")
    yield "67", "every regulated system in the risk register", ok, f"{len(g)} gaps to close"

    from spoke_safety.policy import grade, safe_completion
    sg = grade(safe_completion(0.35, 0.80))
    yield "68", "no harmful answers and no over-refusals", \
        sg["harmful_answers"] == 0 and sg["over_refusals"] == 0, f"{sg['hedged']} hedged"

    from spoke_research.bet import rank
    from spoke_research.brief import BRIEFS, check
    calls = {x["idea"]: x["call"] for x in rank()}
    ready = all(not check(b) for b in BRIEFS if calls[b.idea] == "build now")
    n_build = sum(v == "build now" for v in calls.values())
    n_spike = sum(v == "spike first" for v in calls.values())
    yield "69", "every idea we build has a ready brief", ready, \
        f"{n_build} to build, {n_spike} to test first"

    from spoke_econ.model import Inputs, monthly, tornado
    m = monthly(Inputs())
    yield "70", "positive net; model price matters least", \
        m["net"] > 0 and tornado(Inputs())[-1][0] == "model_per_conv", \
        f"net ${m['net']:,.0f} a month"


def report() -> bool:
    print("Part VII capstone: a platform proposal you can defend")
    ok_all = True
    for ch, name, ok, detail in checks():
        ok_all &= bool(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  ch{ch}  {name:43s} {detail}")
    print(f"{'all checks pass' if ok_all else 'some checks fail'}")
    return ok_all
