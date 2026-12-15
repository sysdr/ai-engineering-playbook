import numpy as np
import pytest
from spoke_embed.corpus import load_corpus, load_questions
from spoke_embed.embedders import LsaEmbedder, normalize
from spoke_embed.index import FlatIndex, IVFIndex, ann_recall
from spoke_embed.keyword import BM25
from spoke_embed.cli import run


def test_normalized_dot_is_cosine():
    v = normalize(np.array([[3.0, 4.0], [1.0, 0.0]]))
    assert np.allclose(np.linalg.norm(v, axis=1), 1)
    assert abs(v[0] @ v[1] - 0.6) < 1e-9


def test_corpus_and_questions_load():
    docs = load_corpus()
    assert len(docs) > 100 and any(d.audience == "staff" for d in docs)
    assert len(load_questions()) == 50
    assert len(load_questions(in_scope_only=False)) == 60


def test_fingerprint_mismatch_is_refused():
    idx = FlatIndex(normalize(np.eye(3)), ["a", "b", "c"], "model-a")
    with pytest.raises(ValueError):
        idx.search(np.array([1.0, 0, 0]), 2, fingerprint="model-b")


def test_keyword_finds_part_numbers():
    docs = load_corpus()
    bm = BM25([d.title + d.text for d in docs], [d.id for d in docs])
    assert bm.search("SC-DR-12 compatible bikes", 3)[0][0] == "part-sc-dr-12"


def test_ivf_trades_recall_for_speed():
    rng = np.random.default_rng(1)
    vecs = normalize(rng.normal(size=(2000, 32)))
    ids = [str(i) for i in range(2000)]
    exact, ivf = FlatIndex(vecs, ids, "x"), IVFIndex(vecs, ids, n_lists=40)
    q = normalize(rng.normal(size=(20, 32)))
    low, high = ann_recall(exact, ivf, q, 10, 1), ann_recall(exact, ivf, q, 10, 40)
    assert high == 1.0 and low < high


def test_lab_pass_bar_offline():
    r = run("lsa")
    assert r["recall_sem"] >= 0.75
