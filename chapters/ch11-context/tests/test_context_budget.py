from spoke_context import budget
from spoke_context.material import SYSTEM, chats, sections, tokens


def test_sections_skip_staff_articles():
    ids = {s["id"].split("#")[0] for s in sections()}
    assert "returns-policy" in ids and not any(i.startswith("staff-") for i in ids)


def test_compact_keeps_facts_and_counts_the_rest():
    turns = [("customer", "It's order #4471, bought on the 3rd."), ("spoke", "Thanks."),
             ("customer", "the weather has been terrible"), ("customer", "it cost $1,999")]
    notes = budget.compact(turns)
    assert "#4471" in notes and "$1,999" in notes and "weather" not in notes
    assert "(2 turns of small talk left out)" in notes


def test_budgeter_always_fits_and_keeps_order_number():
    for b in (800, 1200, 2000):
        for c in chats():
            ctx = budget.budgeted(c, b)
            assert tokens(ctx) <= b
            assert c["needs"][0] in ctx and ctx.startswith(SYSTEM)
            assert ctx.rstrip().endswith(c["question"])


def test_naive_truncation_loses_the_instructions():
    r = budget.audit(chats(), 1200)
    assert r["naive truncation"]["rules"] == 0
    assert r["newest turns"]["order"] == 0
    assert r["budgeter"]["order"] == 1.0 and r["budgeter"]["policy"] >= 0.9


def test_retrieval_miss_is_visible():
    exchange = next(c for c in chats() if c["article"] == "exchanges")
    found = budget.relevant(exchange["question"], 6)
    assert not any(exchange["needs"][1] in s["text"].lower() for s in found)
