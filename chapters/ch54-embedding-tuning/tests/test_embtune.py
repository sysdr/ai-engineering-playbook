import numpy as np
from spoke_gpt import base
from spoke_gpt.tensor import Tensor
from spoke_embtune import adapter, data, encoder, search, tune


def test_embeddings_are_unit_length_and_ignore_padding():
    tok, p, cfg = base.load_base()
    v = encoder.embed(p, cfg, tok, ["free shipping over $50", "free shipping over $50", "x"])
    np.testing.assert_allclose(np.linalg.norm(v, axis=1), 1, atol=1e-5)
    np.testing.assert_allclose(v[0], v[1], atol=1e-6)  # same text, different batch neighbours


def test_info_nce_is_low_when_each_query_matches_its_own_doc():
    eye = np.eye(4)
    good = encoder.info_nce(Tensor(eye), Tensor(eye)).data
    bad = encoder.info_nce(Tensor(eye), Tensor(eye[::-1].copy())).data
    assert good < 0.01 < 5 < bad


def test_training_pairs_come_from_docs_not_from_the_test_questions():
    from spoke_embed.corpus import load_questions
    qs = {q["question"].lower() for q in load_questions()}
    assert not qs & {q for q, _ in data.pairs()}


def test_chunks_carry_their_title_and_stay_short():
    tok = base.tokenizer()
    ch = data.chunks(tok)
    assert all(": " in text for _, text in ch)
    assert max(len(tok.encode(t)) for _, t in ch) <= 64


def test_rrf_rewards_agreement():
    assert search.rrf(["a", "b", "c"], ["b", "a", "c"])[:2] in (["a", "b"], ["b", "a"])
    assert search.rrf(["a", "b"], ["b", "c"])[0] == "b"


def test_a_short_tune_moves_queries_toward_their_docs():
    tok, p, cfg = base.load_base(trainable=True)
    chunks = data.chunks(tok)
    pairs = data.pairs()[:120]
    docs = sorted({d for _, d in pairs})
    chunks = [c for c in chunks if c[0] in docs]

    def margin():
        qv = encoder.embed(p, cfg, tok, [q for q, _ in pairs])
        cv = encoder.embed(p, cfg, tok, [c for _, c in chunks])
        right = np.array([[c[0] == d for c in chunks] for _, d in pairs])
        s = qv @ cv.T
        return float(np.mean([s[i][right[i]].max() - s[i][~right[i]].max() for i in range(len(pairs))]))
    before = margin()
    tune.tune(p, cfg, tok, pairs, chunks, steps=30, bs=8)
    assert margin() > before + 0.05


def test_adapter_starts_as_identity():
    rng = np.random.default_rng(0)
    qv = rng.normal(size=(40, 8)); qv /= np.linalg.norm(qv, axis=1, keepdims=True)
    W = adapter.train_adapter(qv, np.arange(40) % 10, qv[:10], steps=0, bs=8)
    np.testing.assert_allclose(adapter.apply(W, qv), qv, atol=1e-6)
