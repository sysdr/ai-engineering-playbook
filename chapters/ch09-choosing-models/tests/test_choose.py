from playbook import llm
from spoke_choose import cases, compare, sims, tasks


def test_thirty_cases_ten_per_task():
    cs = cases.all_cases()
    assert len(cs) == 30
    assert {c["task"] for c in cs} == {"triage", "reply", "refund"}
    assert all(c["expect"] in cases.INTENTS for c in cs if c["task"] == "triage")


def test_graders_read_text_only():
    tri, rep, ref = (next(c for c in cases.all_cases() if c["task"] == t) for t in ("triage", "reply", "refund"))
    assert tasks.grade(tri, " Order_Status. ")
    assert not tasks.grade(tri, "refund")
    assert tasks.grade(rep, "You have 30 days, ridden under 50 miles.")
    assert not tasks.grade(rep, "You have 30 days.")
    assert tasks.grade(ref, "Bike minus $59.\nREFUND: $1,940.00")
    assert not tasks.grade(ref, "REFUND: 1999")
    assert not tasks.grade(ref, "about 1940 dollars")


def test_trap_case_ignores_late_price_drop():
    last = cases.REFUND[-1]
    assert last[1] == 3100 - 59


def test_harness_uses_playbook_llm():
    fake = sims.fake(sims.PROFILES[0])
    with llm.use(fake):
        r = llm.complete("x", tasks.SYSTEM["triage"], cases.TRIAGE[0][0])
    assert r.text == "order_status" and fake.calls


def test_choice_is_cheapest_model_over_the_bar():
    summary, picks = compare.compare()
    assert picks == {"triage": "haiku-5.5", "reply": "sonnet-5.5", "refund": "opus-5.5"}
    assert summary["refund"]["opus-5.5"]["cost_10k"] > 30 * summary["refund"]["sonnet-5.5"]["cost_10k"]


def test_choose_returns_none_when_nothing_passes():
    summary, _ = compare.compare()
    assert compare.choose(summary, {t: (1.01, 99) for t in summary})["triage"] is None


def test_wilson_low_is_honest_about_small_samples():
    assert 0.55 < compare.wilson_low(9, 10) < 0.6
    assert compare.wilson_low(90, 100) > 0.82
