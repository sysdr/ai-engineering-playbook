import pytest
from spoke_pricing.feedback import weeks
from spoke_pricing.pricing import PLANS, judge


def test_flat_price_loses_on_big_shops_and_overcharges_small_ones():
    j = judge(PLANS["flat $99"])
    assert j["losing"] == 4 and j["overpaying"] == 7


def test_usage_pricing_has_best_margin():
    margins = {k: judge(p)["margin"] for k, p in PLANS.items()}
    assert max(margins, key=margins.get) == "per resolved $0.40"
    assert judge(PLANS["per resolved $0.40"])["losing"] == 0


def test_feedback_loop_cuts_errors_and_leaves_a_tail():
    on, off = weeks(), weeks(loop=False)
    assert off == [pytest.approx(0.08)] * 12
    assert on[-1] == pytest.approx(0.02) and on[0] == pytest.approx(0.08)
    assert weeks(captured=0.2)[4] < on[4]
