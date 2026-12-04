from spoke_errors.taxonomy import CODES, code_note, feedback_coverage, kappa, llm_labeler, saturation, taxonomy
from spoke_errors.traffic import review_notes, traffic


def test_traffic_is_deterministic_and_realistic():
    a, b = traffic(200), traffic(200)
    assert [t.question for t in a] == [t.question for t in b]
    assert 0.2 < sum(bool(t.truth) for t in a) / 200 < 0.5
    assert all("order_status" not in t.tools for t in a if "invented_status" in t.truth)


def test_every_note_template_maps_to_its_own_code():
    from spoke_errors.traffic import NOTES
    for code, notes in NOTES.items():
        for n in notes:
            assert code in code_note(n.replace("{amt}", "900")), n


def test_taxonomy_sorted_by_count_times_harm():
    rows = taxonomy(review_notes(traffic()[:100]))
    prio = [n * sev for _, n, _, sev in rows]
    assert prio == sorted(prio, reverse=True)
    assert rows[0][3] == 3  # the top item harms customers


def test_saturation_reaches_all_codes_in_first_100():
    curve = saturation(review_notes(traffic()[:100]))
    assert curve[-1][1] == len(CODES)


def test_thumbs_down_misses_most_failures():
    c = feedback_coverage(traffic())
    assert c["failed_and_down"] / c["failed"] < 0.1
    assert c["harmful_and_up"] > c["harmful_and_down"]


def test_kappa():
    assert kappa([True, False] * 10, [True, False] * 10) == 1.0
    assert abs(kappa([True, False] * 10, [False, True] * 10) + 1) < 1e-9
    week = traffic(500)
    label = llm_labeler({"partial_answer": 0.3})
    k = kappa(["partial_answer" in t.truth for t in week], [label(t, "partial_answer") for t in week])
    assert k < 0.8
