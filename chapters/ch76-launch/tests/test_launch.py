from spoke_launch.checklist import items
from spoke_launch.report import checks
from spoke_launch.rollout import WEEKS, decide


def test_guardrails():
    assert [decide(w)[0] for w in WEEKS] == ["continue", "pause and fix", "continue",
                                             "continue", "continue"]
    bad = dict(WEEKS[0], complaints_per_1k=5.0)
    assert decide(bad)[0] == "roll back"


def test_checklist_ready():
    assert all(ok for _, ok in items())


def test_part_viii_capstone():
    rows = list(checks())
    assert [r[0] for r in rows] == ["72", "73", "74", "75", "76"] and all(r[2] for r in rows)
