import dataclasses
import numpy as np
from spoke_gpt import base, model, train
from spoke_gpt.tensor import Tensor, no_grad
from spoke_gpt.tokenizer import Tokenizer, train_bpe

TINY = model.Config(vocab=300, ctx=16, d=16, heads=2, layers=1)


def test_bpe_round_trips_any_text_and_merges_frequent_words():
    tok = Tokenizer(train_bpe("the chain the chain the chain skips " * 20, 280))
    for s in ["the chain skips", "zebra 12% café ✓", ""]:
        assert tok.decode(tok.encode(s)) == s
    assert tok.pieces(" chain") == [" chain"]


def test_shipped_tokenizer_compresses_shop_text():
    tok = base.tokenizer()
    text = "Free shipping on orders over $50. Returns are free within 30 days."
    assert tok.vocab_size == 512
    assert len(text) / len(tok.encode(text)) > 2.0  # bytes would be 1.0


def test_causal_mask_means_the_future_cannot_change_the_past():
    p = model.init(TINY)
    a = np.array([[5, 6, 7, 8, 9]])
    b = a.copy(); b[0, -1] = 200
    with no_grad():
        la, lb = model.forward(p, a, TINY).data, model.forward(p, b, TINY).data
    np.testing.assert_allclose(la[0, :4], lb[0, :4], atol=1e-6)
    assert not np.allclose(la[0, 4], lb[0, 4])


def test_without_positions_the_model_cannot_tell_order():
    cfg = dataclasses.replace(TINY, positions=False)
    p, keep = model.init(cfg), {}
    with no_grad():
        model.forward(p, np.array([[3, 3, 3, 3]]), cfg, keep=keep)
    r = keep["resid0"][0]
    np.testing.assert_allclose(r[0], r[3], atol=1e-5)  # same token, same history: same vector


def test_training_lowers_held_out_loss_and_keeps_the_best_step():
    rng = np.random.default_rng(0)
    pattern = np.tile(rng.integers(0, 300, 23), 60)  # a repeating sequence is learnable
    p = model.init(TINY)
    hist = train.pretrain(p, TINY, pattern, pattern, steps=120, bs=8, lr=1e-2,
                          log_every=40, on_log=lambda r: None)
    assert hist[-1][2] < hist[0][2] - 2
    assert abs(train.evaluate(p, TINY, pattern) - min(r[2] for r in hist)) < 1e-4


def test_lora_hook_with_zero_b_changes_nothing():
    p = model.init(TINY)
    x = np.array([[1, 2, 3]])
    with no_grad():
        before = model.forward(p, x, TINY).data
        p["0.q.A"], p["0.q.B"] = Tensor(np.ones((16, 4))), Tensor(np.zeros((4, 16)))
        p["0.q.scale"] = Tensor(np.array(2.0))
        np.testing.assert_allclose(before, model.forward(p, x, TINY).data, atol=1e-6)


def test_save_load_and_greedy_generation_are_deterministic(tmp_path):
    p = model.init(TINY)
    model.save(p, TINY, tmp_path / "m.npz")
    q, cfg = model.load(tmp_path / "m.npz")
    assert cfg == TINY
    a = model.generate(p, TINY, [1, 2], 8, temperature=0)
    assert a == model.generate(q, cfg, [1, 2], 8, temperature=0) and len(a) == 10


def test_shipped_base_model_beats_uniform_guessing_on_held_out_text():
    tok, p, cfg = base.load_base()
    _, val = base.tokens(tok)
    assert train.evaluate(p, cfg, val, n=4) < 0.5 * np.log(cfg.vocab)


def test_longest_copy():
    assert base.longest_copy("xx the chain skips yy", "a the chain skips b") == " the chain skips "
