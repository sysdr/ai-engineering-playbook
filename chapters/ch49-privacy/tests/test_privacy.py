import random

from spoke_privacy.delete import TRACE_OWNER, by_lineage, by_user_id, residual, run, with_scan
from spoke_privacy.stores import build, subject_id

USERS = random.Random(49).sample(sorted(set(TRACE_OWNER.values())), 25)


def test_redaction_at_ingestion_leaves_no_raw_contact_anywhere():
    assert sum(b for _, b in residual(build(True), USERS).values()) == 0
    assert sum(b for _, b in residual(build(False), USERS).values()) > 0


def test_user_id_deletion_misses_derived_copies():
    left = residual(run(by_user_id, build(False), USERS), USERS)
    assert "traces" not in left and {"review notes", "ticket index"} <= set(left)


def test_lineage_reaches_every_store_that_kept_it():
    assert set(residual(run(by_lineage, build(False), USERS), USERS)) == {"notebook export"}


def test_scan_removes_raw_details_but_not_every_copy():
    left = residual(run(with_scan, build(False), USERS), USERS)
    assert left["notebook export"][1] == 0 and left["notebook export"][0] > 0


def test_subject_id_is_stable_and_salted():
    assert subject_id("u1") == subject_id("u1") != subject_id("u1", salt="other")
