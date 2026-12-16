import pytest
from spoke_ux.actions import attention, day
from spoke_ux.patterns import SCREENS, review


def test_attention_falls_with_more_prompts():
    assert attention(1) == pytest.approx(0.95)
    assert attention(80) < attention(20) < attention(5)
    assert attention(0) == 0


def test_risk_based_beats_confirm_all():
    auto, every, risk = day("auto"), day("confirm all"), day("risk-based")
    assert risk["cost"] < every["cost"] < auto["cost"]
    assert risk["approvals"] == 20 and every["approvals"] == 80


def test_screen_review():
    assert len(review(SCREENS["v1 inbox"])) == 4
    assert review(SCREENS["v2 inbox"]) == []
