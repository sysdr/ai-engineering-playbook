import pathlib

from spoke_design.designs import DESIGNS
from spoke_design.rubric import RUBRIC, score, total
from spoke_design.sizing import Load, size

ANSWERS = pathlib.Path(__file__).resolve().parents[1] / "answers"


def test_eight_designs_each_with_numbers_and_a_risk():
    assert len(DESIGNS) == 8 and len({d.name for d in DESIGNS}) == 8
    assert all(any(c.isdigit() for c in d.numbers) and d.risk for d in DESIGNS)


def test_sizing_for_a_million_users():
    s = size(Load())
    assert s["turns"] == 1_200_000 and round(s["peak_rps"], 1) == 1.4
    assert round(s["cost_month"]) == 2332 and round(s["naive_cost_month"]) == 10200
    assert size(Load(small_share=0.0, cached_share=0.0))["cost_month"] == s["naive_cost_month"]


def test_rubric_rewards_specific_sections():
    strong = score((ANSWERS / "strong.md").read_text())
    weak = score((ANSWERS / "weak.md").read_text())
    assert total(strong) == (18, 18) and total(weak)[0] <= 4
    assert set(strong) == set(RUBRIC)
    assert score("## Evals\nWe run evals.\n")["evals"] == 1
