from pathlib import Path

from spoke_incidents.incidents import CASES, INCIDENTS
from spoke_incidents.postmortem import impact
from spoke_incidents.regression import binding_success, suite


def test_every_incident_has_a_kept_regression_case():
    kept = {c[0] for c, keep, *_ in suite() if keep}
    assert {i["key"] for i in INCIDENTS} <= kept


def test_a_case_that_cannot_fail_is_dropped():
    rows = {c[1]: keep for c, keep, *_ in suite()}
    assert rows["What is your returns policy?"] is False
    assert len(CASES) == 11


def test_deny_by_default_closes_the_gap_ch47_left():
    assert binding_success(False) > 0.1
    assert binding_success(True) == 0


def test_postmortem_numbers_come_from_traces():
    i = impact()
    text = (Path(__file__).parents[1] / "postmortems" / "2026-11-stale-returns-window.md").read_text()
    assert f"{i['conversations']} conversations" in text and f"{i['customers']} customers" in text
    assert f"{i['asking for a refund']} of them" in text
