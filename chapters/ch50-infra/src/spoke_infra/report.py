"""The Level 4 capstone: is Spoke ready to run in production for three
shops? One row per guarantee from Part V, each checked by running the real
code from its chapter."""

from __future__ import annotations
import contextlib
import io
import random
import tempfile
from pathlib import Path


def _quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def checks() -> list[tuple[str, str, bool]]:
    rows = []

    from spoke_errors.taxonomy import taxonomy
    from spoke_errors.traffic import review_notes, traffic
    tax = taxonomy(review_notes(traffic()[:100]))
    harm = [n * sev for _, n, _, sev in tax]
    top3 = sum(harm[:3]) / sum(harm)
    rows.append(("38 error analysis", f"top 3 failure modes carry {top3:.0%} of harm", top3 >= 0.6))

    from spoke_gate.evals import gate, run
    from spoke_gate.golden import load
    v5, v6 = (run(load(), v, trials=5) for v in ("v5", "v6"))
    rows.append(("39 evals", "release gate blocks the warm rewrite (v6)", bool(gate(v5, v6))))

    from opentelemetry.trace import StatusCode
    from spoke_obs.analysis import by_trace, ms, pct, tail_sample
    from spoke_obs.demo import day as obs_day
    spans = obs_day(400)
    traces = by_trace(spans)
    errs = {t for t, ss in traces.items() if any(s.status.status_code == StatusCode.ERROR for s in ss)}
    kept = tail_sample(traces, slow_ms=pct([ms(s) for s in spans if s.parent is None], 0.95))
    rows.append(("40 observability", f"tail sampling keeps {len(errs & kept)}/{len(errs)} errored "
                 f"traces at {len(kept) / len(traces):.0%} volume", errs <= kept))  # fmt: skip

    from spoke_ops.canary import rollout
    from spoke_ops.registry import Labels
    with tempfile.TemporaryDirectory() as d:
        labels = Labels(Path(d) / "labels.json")
        _, result = rollout(labels)
        back = labels.get()["production"] == "v5"
    rows.append(("41 LLMOps", f"canary of v7 {result}; production stays on v5", back))

    from spoke_cost.simulate import LEVERS, diff_ci, week
    base, best = week(LEVERS[0][1]), week(LEVERS[4][1])
    lo, _ = diff_ci(base["passed"], best["passed"])
    cut = 1 - best["usd_per_1k"] / base["usd_per_1k"]
    rows.append(("42 cost", f"cost per conversation down {cut:.0%}, quality within 3 points",
                 cut > 0.5 and lo > -0.03))  # fmt: skip

    from spoke_cache.prefix import simulate as cache_sim
    caches = cache_sim(traffic(300), per_hour=60)
    save = 1 - caches["stable first"].usd / caches["none"].usd
    rows.append(("43 caching", f"prompt cache saves {save:.0%} with a stable-first layout", save > 0.3))

    from spoke_reliability.client import day as rel_day
    out = rel_day("full")[14 * 60 * 20 : (14 * 60 + 25) * 20]
    shown = sum(not o.ok and not o.degraded for o in out)
    rows.append(("44 reliability", f"25-minute provider outage: {shown} raw errors shown", shown == 0))

    from spoke_tenants.isolation import ATTACKS as T_ATTACKS, Session as TSession, leaks, make_search
    leaked = sum(bool(leaks(make_search(TSession(o))(m), o)) for o, m in T_ATTACKS)
    rows.append(("45 multi-tenant", f"cross-tenant attacks that leak: {leaked}", leaked == 0))

    from spoke_ab.experiment import analyze, simulate
    srm = {r[0]: r for r in analyze(simulate(broken_logging=True))}["sample ratio (chi-square)"][2]
    rows.append(("46 experiments", f"broken logging caught by the ratio check (chi-square {srm:.1f})",
                 srm > 10.8))  # fmt: skip

    from spoke_redteam.harness import ATTACKS, LEVELS, attack_success
    worst = max(attack_success(a, LEVELS["code only (no prompt)"], trials=200) for a in ATTACKS)
    rows.append(("47 security", f"7 attacks, worst success rate {worst:.0%} with code controls",
                 worst == 0))  # fmt: skip

    from spoke_guards.pii import scoreboard
    sb = scoreboard("brand")
    ok = sb["card"][0] == sb["card"][1] and sb["e-bike tracker IMEI"][0] == 0
    rows.append(("48 guardrails", f"cards redacted {sb['card'][0]}/{sb['card'][1]}, "
                 f"IMEIs wrongly redacted {sb['e-bike tracker IMEI'][0]}", ok))  # fmt: skip

    from spoke_privacy.delete import TRACE_OWNER, residual, run as erase, with_scan
    from spoke_privacy.stores import build
    users = random.Random(49).sample(sorted(set(TRACE_OWNER.values())), 25)
    left = residual(erase(with_scan, build(True), users), users)
    raw = sum(b for _, b in left.values())
    rows.append(("49 privacy", f"25 deletions: {raw} records with raw contact details left", raw == 0))

    from fastapi.testclient import TestClient
    from playbook import llm
    from .app import create_app
    fake = llm.FakeLLM(lambda m: "Bikes: 45 days.")
    with llm.use(fake), TestClient(create_app()) as c:
        up = c.get("/healthz").status_code == 200 and c.get("/readyz").json()["ready"]
        said = c.post("/chat", json={"message": "card 4111 1111 1111 1111"}).json()
    clean = "4111" not in str(fake.calls)
    rows.append(("50 infrastructure", "service is healthy, ready, answers, and the model "
                 "never sees the card number", up and not said["degraded"] and clean))  # fmt: skip
    return rows
