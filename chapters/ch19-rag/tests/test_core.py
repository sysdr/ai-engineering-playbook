from spoke_rag.chunking import chunk_markdown
from spoke_rag.metrics import recall_at_k, mrr
from spoke_rag.hybrid import reciprocal_rank_fusion

DOC = """# Returns
You can return bikes within 30 days.

| Item | Window |
| --- | --- |
| Bikes | 30 days |
| Parts | 60 days |

## Damaged items
""" + ("Photograph the damage. " * 60) + "\n\n" + ("Email support. " * 60)

def test_tables_stay_whole():
    chunks = chunk_markdown("returns", DOC, max_words=80, overlap=10)
    assert any("| Parts | 60 days |" in c.text and "| Item |" in c.text for c in chunks)
    assert {c.heading for c in chunks} == {"Returns", "Damaged items"}

def test_recall_and_mrr():
    res = {"q1": ["a", "b"], "q2": ["c", "d", "x"]}
    gold = {"q1": {"b"}, "q2": {"x"}}
    assert recall_at_k(res, gold, k=2) == 0.5
    assert abs(mrr(res, gold) - (0.5 + 1/3) / 2) < 1e-9

def test_rrf_rewards_agreement():
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["b", "c", "a"]])
    assert fused[0] == "b"
