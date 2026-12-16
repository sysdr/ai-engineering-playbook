import numpy as np
import pytest

from spoke_llm import attention, corpus, sample, tokens


@pytest.fixture(scope="module")
def tok():
    return tokens.shop_tokenizer()


@pytest.mark.parametrize("text", ["My chain keeps falling off", "SC-TR-4040 costs $62.00",
                                  "Mi cadena se sale", "我的链条总是掉", "emoji 🚲 ok", ""])
def test_any_text_round_trips(tok, text):
    assert tok.decode(tok.encode(text)) == text


def test_shop_words_are_cheap_and_other_text_is_not(tok):
    per_char = lambda s: len(tok.encode(s)) / len(s)  # noqa: E731
    assert len(tok.encode(" chain")) == 1
    assert per_char("我的链条总是掉") == 3.0               # one token per UTF-8 byte
    assert per_char("Mi cadena se sale constantemente") > per_char("My chain keeps falling off")


def test_numbers_split_into_digits(tok):
    assert tok.pieces(" $1,999") == [" $", "1", ",", "9", "9", "9"]
    assert all(len(p.strip()) <= 1 for p in tok.pieces("1999"))


def test_attention_rows_are_distributions_and_causal():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(6, 8))
    W = [rng.normal(size=(8, 8)) for _ in range(3)]
    out, w = attention.attention(x, *W)
    assert np.allclose(w.sum(axis=1), 1)
    assert np.all(w[np.triu_indices(6, 1)] == 0)
    x2 = x.copy()
    x2[4:] = rng.normal(size=(2, 8))                 # change only the last two tokens
    out2, _ = attention.attention(x2, *W)
    assert np.allclose(out[:4], out2[:4])            # earlier outputs cannot see them


def test_it_looks_back_at_chain():
    _, w = attention.demo(["my", "chain", "slips", "when", "it", "is", "wet"])
    row = w[4, :4]
    assert row.argmax() == 1


def test_greedy_is_deterministic_and_repetitive(tok):
    counts = sample.bigram_counts(tok.encode(corpus.text()), 800)
    a = sample.generate(tok, counts, "Your chain", 40, seed=0, temperature=0)
    b = sample.generate(tok, counts, "Your chain", 40, seed=9, temperature=0)
    assert a == b and sample.distinct_ratio(a) < 0.3


def test_temperature_trades_repetition_for_junk(tok):
    counts = sample.bigram_counts(tok.encode(corpus.text()), 800)
    def stats(**kw):
        outs = [sample.generate(tok, counts, "Your chain", 40, seed=s, **kw) for s in range(20)]
        return (np.mean([sample.distinct_ratio(o) for o in outs]),
                np.mean([sample.junk_share(o) for o in outs]))
    cold, hot = stats(temperature=0.7), stats(temperature=1.5)
    nucleus = stats(temperature=1.0, top_p=0.9)
    assert hot[0] > cold[0] and hot[1] > cold[1]
    assert nucleus[1] < stats(temperature=1.0)[1]


def test_tiny_top_p_is_greedy():
    logits = np.array([0.1, 2.0, 1.9, -1.0])
    rng = np.random.default_rng(0)
    assert {sample.next_token(logits, rng, 1.0, top_p=0.01) for _ in range(50)} == {1}
