import pytest
from spoke_arch import load, review


def test_load_numbers_follow_from_traffic():
    r = load.load(load.Traffic())
    assert r["messages"] == 2_400_000
    assert r["peak_rps"] == pytest.approx(2_400_000 / (30 * 86400) * 5)
    assert 9_000 < r["cost_month"] < 12_000


def test_cache_reads_cut_cost():
    t = load.Traffic()
    no_cache = load.Traffic(steps=[load.Step(s.name, s.model, s.tokens_in, s.tokens_out, 0.0, s.secs_p95)
                                   for s in t.steps])
    assert load.load(no_cache)["cost_month"] > 1.3 * load.load(t)["cost_month"]


def test_v1_has_blockers_and_v2_has_none():
    r = load.load(load.Traffic())
    v1 = review.review(review.V1, r, redaction=False, eu_users=True)
    assert sum(s == "blocker" for s, _ in v1) == 4 and v1[0][0] == "blocker"
    assert review.review(review.v2(), r, redaction=True, eu_users=True) == []


def test_growth_triggers_a_rate_limit_finding():
    r = load.load(load.Traffic(users=3_000_000))
    msgs = [m for _, m in review.review(review.v2(), r, redaction=True, eu_users=True)]
    assert any("headroom" in m and "sonnet" in m for m in msgs)


def test_index_size():
    assert load.index_gb() == pytest.approx(0.295, abs=0.001)
