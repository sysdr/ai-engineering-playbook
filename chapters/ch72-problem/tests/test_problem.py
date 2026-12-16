from spoke_problem.check import Candidate, candidates, run_intake, value


def test_intake_on_twenty_examples():
    r = run_intake()
    assert (r["right"], r["unsure"], r["wrong"]) == (17, 1, 2)


def test_calls():
    calls = {c.name: value(c)["call"] for c in candidates()}
    assert calls == {"repair intake": "build", "review replies": "too small",
                     "stock reorder": "drop", "bike fit advice": "drop"}


def test_uncertain_but_positive_needs_more_examples():
    c = Candidate("x", 40, 10, 10, 15, 2, 3)
    v = value(c)
    assert v["net"] > 100 and v["net_low"] < 0 and v["call"] == "collect 100 more examples"
