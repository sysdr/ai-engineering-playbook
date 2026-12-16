from spoke_lead import proposal
from spoke_lead.proposal import MILESTONES, Milestone, check
from spoke_lead.report import checks


def test_every_part_vii_check_passes():
    rows = list(checks())
    assert [r[0] for r in rows] == ["64", "65", "66", "67", "68", "69", "70"]
    assert all(r[2] for r in rows)


def test_proposal_is_ready_and_uses_live_numbers():
    assert check(proposal.ASK, proposal.STOP, MILESTONES) == []
    text = proposal.render()
    assert "3 of 8" in text and "$429,420" in text


def test_proposal_check_finds_problems():
    ms = [Milestone("redaction", "", "Q2", "")]
    issues = check({}, [], ms)
    assert len(issues) == 5
