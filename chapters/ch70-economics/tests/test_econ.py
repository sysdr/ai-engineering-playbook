import pytest
from spoke_econ.model import SCENARIOS, Inputs, monthly, tornado


def test_month():
    m = monthly(Inputs())
    assert m["savings"] == pytest.approx(588_000)
    assert m["net"] == pytest.approx(429_420)
    assert m["payback_months"] < 1


def test_model_price_matters_least():
    names = [n for n, _ in tornado(Inputs())]
    assert names[0] == "ticket_cost" and names[-1] == "model_per_conv"


def test_dearer_model_wins_on_quality():
    nets = {k: monthly(v)["net"] for k, v in SCENARIOS.items()}
    assert nets["large model, 5x dearer"] > nets["today (middle model)"] > nets["small model, 5x cheaper"]


def test_negative_net_never_pays_back():
    assert monthly(Inputs(resolve=0.05))["payback_months"] == float("inf")
