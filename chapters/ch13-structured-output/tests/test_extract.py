import pytest
from playbook import llm
from spoke_extract import extract, refund, sim
from spoke_extract.invoices import make
from spoke_extract.schema import Invoice, business_checks


def test_truth_is_schema_valid_and_passes_checks():
    for x in make():
        inv = Invoice.model_validate(x["truth"])
        assert business_checks(inv, x["text"]) == []


def test_checks_catch_arithmetic_and_invented_values():
    x = next(i for i in make() if i["truth"]["po_number"] is None)
    bad = dict(x["truth"], total=x["truth"]["total"] + 9, po_number="PO-9999")
    errors = business_checks(Invoice.model_validate(bad), x["text"])
    assert any("total is" in e for e in errors) and any("po_number" in e for e in errors)


def test_find_json_tolerates_fences_and_chatter():
    assert extract.find_json('Here it is:\n```json\n{"a": 1}\n```') == '{"a": 1}'


def test_repair_loop_sends_errors_back():
    fake = sim.model()
    with llm.use(fake):
        results = [extract.extract(x["text"]) for x in make()]
    assert any(n > 1 for _, n in results)
    repaired_call = next(c for c in fake.calls if len(c) > 2)
    assert "Fix these problems" in repaired_call[-1]["content"]


@pytest.mark.parametrize("setup,accepted,wrong", [("parse once", 26, 2),
                                                  ("validate + repair", 40, 3),
                                                  ("validate + checks + repair", 39, 0)])
def test_each_layer_changes_the_numbers(setup, accepted, wrong):
    r = extract.score(setup)
    assert round(r["accepted"] * 40) == accepted and round(r["wrong_but_accepted"] * 40) == wrong


def test_strict_mode_needs_fewer_calls():
    assert extract.score("strict + checks")["attempts"] < extract.score("validate + checks + repair")["attempts"]


def test_refund_quote_applies_policy():
    assert refund.refund_quote("bike", 1999, 10, "mail", miles_ridden=12) == 1940
    assert refund.refund_quote("bike", 1999, 10, "mail", miles_ridden=60) == 0
    assert refund.refund_quote("part", 120, 9, "not_returned", price_now=96, drop_days_after_purchase=9) == 24
    assert refund.refund_quote("custom", 780, 2, "store") == 0


def test_tool_loop_gets_all_ten_refund_cases():
    assert refund.score() == (10, 10)
