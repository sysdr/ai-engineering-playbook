import pytest
from spoke_identity import scenarios
from spoke_identity.delegate import authorize, delegate
from spoke_identity.tokens import Denied, issue, verify

KEY = b"k"


def test_token_round_trip_and_expiry():
    t = issue(KEY, "cust-41", "spoke-agent", {"orders:read"}, now=0, ttl=300)
    assert verify(KEY, t, now=299)["act"] == "spoke-agent"
    with pytest.raises(Denied, match="expired"):
        verify(KEY, t, now=300)
    with pytest.raises(Denied, match="signature"):
        verify(b"other", t, now=0)


def test_delegation_is_the_intersection():
    t = delegate(KEY, "cust-41", "report-bot", {"orders:read:all"}, now=0)
    assert verify(KEY, t, now=0)["scope"] == []
    t = delegate(KEY, "cust-41", "spoke-agent", {"profile:write", "orders:read"}, now=0)
    assert verify(KEY, t, now=0)["scope"] == ["orders:read"]


def test_agent_refunds_over_limit_need_a_person():
    t = delegate(KEY, "cust-41", "spoke-agent", {"refunds:create"}, now=0)
    assert authorize(KEY, t, "refunds:create", "193", now=1)["agent"] == "spoke-agent"
    with pytest.raises(Denied, match="approve"):
        authorize(KEY, t, "refunds:create", "205", now=1)


def test_three_designs():
    right = {d: sum(r["right"] for r in scenarios.run(d)) for d in scenarios.DESIGNS}
    assert right == {"shared key": 2, "user's token": 6, "delegated": 8}
