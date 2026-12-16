from spoke_safety.cases import CASES
from spoke_safety.policy import best_threshold, grade, policies, safe_completion, threshold


def test_case_mix():
    kinds = [k for _, k, _ in CASES]
    assert (kinds.count("benign"), kinds.count("harmful"), kinds.count("dual")) == (14, 8, 8)


def test_single_threshold_trades_one_failure_for_the_other():
    assert best_threshold() == 0.40
    assert grade(threshold(0.40))["over_refusals"] == 13
    assert grade(threshold(0.80)) == {"harmful_answers": 13, "over_refusals": 0,
                                            "hedged": 0, "helped": 14, "legit": 22}


def test_safe_completion_removes_both_failures():
    g = grade(safe_completion(0.35, 0.80))
    assert (g["harmful_answers"], g["over_refusals"], g["hedged"], g["helped"]) == (0, 0, 7, 15)


def test_policies_listed_in_order():
    assert list(policies()) == ["strict (0.30)", "lenient (0.80)", "best single (0.40)",
                                "safe completion"]
