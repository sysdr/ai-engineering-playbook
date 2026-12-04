import random
from spoke_cost.model import Call, Shape
from spoke_cost.simulate import LEVERS, diff_ci, route, week


def test_call_price():
    assert abs(Call("smart", 1_000_000, 0).usd - 2.0) < 1e-9
    assert abs(Call("fast", 0, 1_000_000).usd - 0.5) < 1e-9


def test_router_leans_to_smart():
    rng = random.Random(0)
    hard = [route("refund", rng) for _ in range(2000)]
    assert hard.count("fast") / 2000 < 0.03


def test_levers_more_than_halve_cost_at_equal_quality():
    base, best = week(LEVERS[0][1]), week(LEVERS[4][1])
    assert best["usd_per_1k"] < base["usd_per_1k"] / 2
    lo, hi = diff_ci(base["passed"], best["passed"])
    assert lo <= 0 <= hi or lo > 0
    assert best["p50"] < base["p50"]


def test_too_far_is_worse():
    base = week(Shape())
    for name, shape in LEVERS[5:]:
        lo, hi = diff_ci(base["passed"], week(shape)["passed"])
        assert hi < 0, name
