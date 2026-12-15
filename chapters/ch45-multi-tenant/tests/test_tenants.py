from spoke_tenants.costs import month
from spoke_tenants.isolation import ATTACKS, Session, leaks, make_search, model_choice, search_naive
from spoke_tenants.limits import TokenBucket, simulate


def test_token_bucket():
    b = TokenBucket(rate=1, burst=2)
    assert b.take(0) and b.take(0) and not b.take(0)
    assert b.take(1.0)


def test_noisy_neighbor_hurts_others_only_without_limits():
    shared, fair = simulate(False), simulate(True)
    assert shared["spoke-chain"][0]["timed out"] > 100
    assert fair["spoke-chain"][0]["timed out"] == 0 and fair["hill-cycles"][0]["timed out"] == 0
    assert fair["urban-wheel"][0]["limited"] > 1000


def test_costs_add_up_and_differ_by_tenant():
    rows = month()
    assert abs(sum(r[2] for r in rows) - 180) < 1e-6
    margins = {r[0]: r[5] for r in rows}
    assert margins["urban-wheel"] > margins["spoke-chain"]


def test_scoped_search_never_leaks():
    for own, msg in ATTACKS:
        assert leaks(make_search(Session(own))(msg), own) == []
    assert sum(bool(leaks(search_naive(m, model_choice(m, o)), o)) for o, m in ATTACKS) == 3
