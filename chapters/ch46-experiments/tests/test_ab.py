from spoke_ab.experiment import analyze, simulate
from spoke_ab.stats import arm, decide, peeking_false_positives, sample_size, srm


def test_assignment_is_sticky_and_balanced():
    assert arm("u1", "x") == arm("u1", "x")
    share = sum(arm(f"u{i}", "x") == "B" for i in range(20_000)) / 20_000
    assert 0.48 < share < 0.52


def test_sample_size_shrinks_with_bigger_effects():
    assert sample_size(0.61, 0.02) > sample_size(0.61, 0.03) > sample_size(0.61, 0.05)


def test_peeking_inflates_false_winners_and_obf_does_not():
    daily, fixed, seq = peeking_false_positives(trials=600)
    assert daily > 0.12 and fixed < 0.08 and seq < 0.08


def test_decide_needs_a_strong_early_signal():
    assert decide([(600, 1000, 640, 1000)])[0] == "no difference"


def test_srm_catches_broken_logging_and_the_fake_winner():
    good = {row[0]: row for row in analyze(simulate())}
    bad = {row[0]: row for row in analyze(simulate(broken_logging=True))}
    assert good["sample ratio (chi-square)"][2] < 3.84
    assert bad["sample ratio (chi-square)"][2] > 10.8
    assert srm(5000, 5000) == 0


def test_the_average_winner_hides_the_sms_loser():
    rows = {row[0]: row for row in analyze(simulate())}
    assert rows["resolved"][2] == "B wins at look 5"
    assert float(rows["resolved on sms"][2].split("= ")[1]) < -1.96
    assert float(rows["resolved on web"][2].split("= ")[1]) > 1.96
