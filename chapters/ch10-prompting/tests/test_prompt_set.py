from playbook import llm
from spoke_prompt import cases, score, sim


def test_thirty_cases_with_unique_ids():
    cs = cases.cases()
    assert len(cs) == 30 and len({c["id"] for c in cs}) == 30


def test_check_reports_each_reason():
    case = next(c for c in cases.cases() if c["id"] == "p03")
    assert score.check(case, "Mailing a bike back costs $59.") == []
    assert score.check(case, "There is a shipping fee.") == ["missing '$59'"]
    assert "makes a promise" in score.check(case, "It costs $59, I promise.")
    assert score.check(case, "$59. A. B. C.") == ["4 sentences"]


def test_prompts_carry_the_policy():
    assert "{policy}" not in score.load("v3") and "Returns:" in score.load("v3")
    assert "Returns:" not in score.load("v1")


def test_versions_improve_then_regress():
    v2, v3, v4, v5 = (score.score(v) for v in ("v2", "v3", "v4", "v5"))
    ok = lambda f: sum(not x for x in f.values())  # noqa: E731
    assert ok(v2) < ok(v3) < ok(v5) == 30
    fixed, broken = score.diff(v3, v4)
    assert broken == ["x01", "x02", "x03"] and not fixed


def test_v3_failures_are_the_two_known_ones():
    f = score.score("v3")
    assert sorted(k for k, v in f.items() if v) == ["p16", "s06"]


def test_simulated_model_goes_through_playbook_llm():
    fake = sim.model()
    with llm.use(fake):
        llm.complete("smart", score.load("v3"), "Do gift cards run out?")
    assert fake.calls[0][0]["role"] == "system"
