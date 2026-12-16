from collections import Counter

from spoke_govern.classify import classify, duties
from spoke_govern.register import REGISTER, Risk, gaps
from spoke_govern.systems import SYSTEMS


def test_tiers():
    c = Counter(classify(s)[0] for s in SYSTEMS.values())
    assert c == {"prohibited": 1, "high-risk": 2, "transparency": 3, "minimal": 5}
    assert classify(SYSTEMS["fraud-check"])[0] == "minimal"


def test_credit_scoring_needs_rights_assessment():
    assert any("Art. 27" in d for d in duties(SYSTEMS["bike-finance"]))
    assert not any("Art. 27" in d for d in duties(SYSTEMS["cv-screen"]))


def test_register_gaps():
    g = gaps(REGISTER, SYSTEMS)
    assert len(g) == 7 and g[0].startswith("store-mood-cam")


def test_unregistered_system_is_a_gap():
    systems = {**SYSTEMS, "loyalty-bot": {"talks_to_people": True, "role": "provider"}}
    assert "loyalty-bot: transparency system with no risks registered" in gaps(REGISTER, systems)
    assert gaps([Risk("x", "y", 1, 1, "team", "")], {}) == []
