from spoke_gate.cli import labeled
from spoke_gate.evals import calibrate, check, corrected, gate, run
from spoke_gate.golden import build, load
from spoke_gate.system import Answer


def test_golden_file_matches_builder():
    assert load() == build()
    assert len(load()) == 48


def test_checks():
    a = Answer("You can return a bike within 45 days.", ["order_status"])
    assert check("mentions", "45 days", a) and check("lacks", "30 days", a)
    assert check("calls", "order_status", a) and check("not_calls", "request_refund", a)
    assert not check("plain_text", None, Answer("| a |\n**b**"))
    assert not check("max_words", 3, a)


def test_v2_rubric_beats_v1():
    agree = lambda pairs: sum(h == j for h, j in pairs) / len(pairs)  # noqa: E731
    v1, v2 = labeled("v1"), labeled("v2")
    assert agree(v2) > agree(v1) + 0.1
    assert calibrate(v2)[0] > 0.9


def test_correction_undoes_known_judge_error():
    tpr, tnr, true_rate = 0.9, 0.8, 0.7
    observed = true_rate * tpr + (1 - true_rate) * (1 - tnr)
    assert abs(corrected(observed, tpr, tnr) - true_rate) < 1e-9


def test_gate_ships_the_fix_and_blocks_the_warm_rewrite():
    cases = load()
    v4, v5, v6 = (run(cases, v, trials=5) for v in ("v4", "v5", "v6"))
    assert gate(v4, v5) == []
    reasons = gate(v5, v6)
    assert any(r.startswith("missed_handoff") for r in reasons)
