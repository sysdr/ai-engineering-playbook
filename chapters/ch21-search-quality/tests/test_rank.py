import numpy as np
from spoke_embed.metrics import ndcg_at_k
from spoke_rank.cli import evaluate
from spoke_rank.judgments import ipw_relevance, simulate_clicks
from spoke_rank.understand import Speller, expand, route


def test_ndcg_rewards_grades_and_position():
    g = {"a": 3, "b": 1}
    assert ndcg_at_k(["a", "b"], g) == 1.0
    assert ndcg_at_k(["b", "a"], g) < 1.0 and ndcg_at_k(["x", "a"], g) < ndcg_at_k(["a", "x"], g)


def test_router():
    assert route("SC-DR-12 compatible bikes") == "lookup"
    assert route("where is my order 4411") == "orders"
    assert route("how do I fix squeaky brakes") == "rag"


def test_speller_and_synonyms():
    sp = Speller(["derailleur warranty returns battery"])
    assert sp.fix("warrenty batery") == "warranty battery"
    assert "return" in expand("can I send back my bike")


def test_clicks_are_position_biased_and_ipw_fixes_it():
    true_rel = np.array([0.2, 0.2, 0.2, 0.8, 0.2, 0.2, 0.2, 0.2])   # best doc sits at rank 4
    clicks, exam = simulate_clicks(true_rel, 200_000, eta=1.5)
    assert np.argmax(clicks) == 0                                   # raw clicks crown rank 1
    assert np.argmax(ipw_relevance(clicks, exam, 200_000)) == 3     # IPW finds the real winner


def test_learned_ranker_beats_hybrid_on_held_out_queries():
    m = evaluate()
    assert m["learned"] > m["hybrid"]
