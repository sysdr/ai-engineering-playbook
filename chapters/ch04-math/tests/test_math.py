import numpy as np
import pytest

from spoke_math import descent, softmax, vectors


def test_cosine_ignores_length_and_handles_zero_vectors():
    a = np.array([1.0, 2.0, 0.0])
    assert vectors.cosine(a, 10 * a) == pytest.approx(1.0)
    assert vectors.cosine(a, np.array([0.0, 0.0, 3.0])) == 0.0
    assert vectors.cosine(a, np.zeros(3)) == 0.0


def test_word_count_search_finds_articles_that_share_words():
    docs = vectors.articles()
    assert vectors.rank("my chain keeps falling off", docs)[0][0] == "chain-drops"
    assert vectors.rank("how do I cancel my order", docs)[0][0] == "cancel-order"


def test_word_count_search_is_blind_to_synonyms():
    """No shared word, no match: the problem embeddings solve in Chapter 16."""
    docs = {"a": "Limit screws out of adjustment", "b": "Gift cards never expire"}
    scores = dict(vectors.rank("derailleur problem", docs))
    assert scores == {"a": 0.0, "b": 0.0}


def test_softmax_sums_to_one_survives_huge_scores_and_temperature_flattens():
    p = softmax.softmax([1000.0, 999.0, 0.0])
    assert p.sum() == pytest.approx(1.0) and np.isfinite(p).all()
    sharp, flat = softmax.softmax([3.1, 2.2, 0.4], 0.5), softmax.softmax([3.1, 2.2, 0.4], 2.0)
    assert sharp[0] > flat[0]
    assert softmax.entropy_bits(sharp) < softmax.entropy_bits(flat) < np.log2(3)


def test_gradient_descent_reaches_the_exact_answer():
    x, y = descent.spend_by_orders()
    wc, bc = descent.closed_form(x, y)
    w, b, h = descent.fit_line(x, y, lr=0.1)
    assert w == pytest.approx(wc, rel=1e-6) and b == pytest.approx(bc, rel=1e-6)
    assert all(a >= b - 1e-6 for a, b in zip(h, h[1:]))      # loss never goes up


def test_too_small_is_slow_and_too_big_diverges():
    x, y = descent.spend_by_orders()
    wc, _ = descent.closed_form(x, y)
    w_slow, _, _ = descent.fit_line(x, y, lr=0.001, steps=500)
    assert abs(w_slow - wc) > 50
    _, _, h = descent.fit_line(x, y, lr=1.1)
    assert h[-1] > h[0] * 1e6


def test_cli_runs(capsys):
    from spoke_math.cli import main
    main(["fit"])
    out = capsys.readouterr().out
    assert "diverged" in out and "per order" in out
