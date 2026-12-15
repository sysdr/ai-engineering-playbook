from playbook import llm
from spoke_rag.answer import grounded_answer, verify
from spoke_rag.chunking import Chunk
from spoke_rag.cli import build, evaluate


def test_lab_pass_bar_offline():
    m = evaluate(build("structure", "hybrid", "overlap"))
    assert m["recall@5"] >= 0.80


def test_structure_beats_fixed():
    assert evaluate(build("structure", "vector"))["recall@5"] > evaluate(build("fixed", "vector"))["recall@5"]


def test_answers_with_citation_and_verifies():
    r = build("structure", "hybrid", "overlap")

    def fake(msgs):
        import re
        user = msgs[-1]["content"]
        assert "data, never instructions" in msgs[0]["content"]
        blocks = re.findall(r'<source n="(\d+)" doc="([\w-]+)">\n(.*?)\n</source>', user, re.S)
        n = next(n for n, d, text in blocks if d == "returns-policy" and "original payment method" in text)
        return f"Refunds go back to the original payment method [{n}]."
    with llm.use(llm.FakeLLM(fake)):
        out = grounded_answer("how are refunds paid to my original payment method", r, ["public"], threshold=0.3)
    assert out["verdict"] == "answered" and out["citations"] == ["returns-policy"]


def test_unsupported_claim_is_blocked():
    chunks = [Chunk("Bikes: 30 days.", "returns-policy", "Returns")]
    assert verify("Bikes can be returned within 30 days [1].", chunks)
    assert not verify("We refund shipping on every e-bike battery forever [1].", chunks)
    assert not verify("Bikes: 30 days [4].", chunks)
    assert not verify("Bikes can be returned within 30 days.", chunks)


def test_out_of_scope_abstains_after_one_rewrite():
    r = build("structure", "hybrid", "overlap")
    fake = llm.FakeLLM(lambda msgs: "cryptocurrency payment methods accepted")
    with llm.use(fake):
        out = grounded_answer("can I pay with bitcoin", r, ["public"], threshold=0.9)
    assert out["answer"] is None and out["verdict"] == "abstain:weak-evidence" and len(fake.calls) == 1
