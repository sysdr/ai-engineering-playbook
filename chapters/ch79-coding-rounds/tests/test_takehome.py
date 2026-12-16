import pathlib

from playbook import llm

from spoke_takehome.check import checks
from spoke_takehome.evals import evaluate
from spoke_takehome.index import BM25, load
from spoke_takehome.service import answer, offline


def test_staff_articles_are_never_indexed():
    docs = load()
    assert len(docs) == 40 and len(load(audience="")) == 46
    assert "staff-return-abuse" not in docs


def test_answers_cite_retrieved_articles_or_abstain():
    docs = load()
    index = BM25(docs)
    with llm.use(offline()):
        a = answer("my chain keeps falling off when i shift to the smallest gear", index, docs)
        assert a.citations == ["chain-drops"] and not a.abstained
        assert answer("do you sell scooters", index, docs).abstained
    lying = llm.FakeLLM(lambda msgs: "Yes, see [not-an-article].")
    with llm.use(lying):
        assert answer("my chain keeps falling off", index, docs).abstained


def test_eval_numbers_and_stemming_gain():
    r = evaluate()
    assert round(r["hit@3"], 2) == 0.82 and round(r["cited right"], 2) == 0.70
    assert round(r["abstained out of scope"], 2) == 0.80
    assert evaluate(stemming=False)["cited right"] < r["cited right"]


def test_submission_is_ready():
    root = pathlib.Path(__file__).resolve().parents[1]
    assert all(ok for ok, _ in checks(root))
