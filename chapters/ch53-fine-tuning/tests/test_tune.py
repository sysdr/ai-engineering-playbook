import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import no_grad
from spoke_tune import lora, quant, router, sft, tickets


def test_held_out_templates_never_appear_in_training():
    train = {t for t, _ in tickets.make(800, "train")}
    test = tickets.make(200, "test")
    assert not train & {t for t, _ in test}
    assert {i for _, i in test} == set(tickets.INTENTS)


def test_mask_covers_only_the_answer_tokens():
    tok = base.tokenizer()
    X, Y, M = router.build(tok, [("where is order SC-12345?", "order")], 64)
    answer = tok.decode(Y[0][M[0] == 1])
    assert answer == " order\n"


def test_lora_starts_as_the_base_model_and_merges_exactly():
    tok, p, cfg = base.load_base()
    x = np.array([tok.encode("Ticket: my chain skips\nIntent:")])
    with no_grad():
        before = model.forward(p, x, cfg).data
        lora.attach(p, ("q", "v"))
        np.testing.assert_allclose(before, model.forward(p, x, cfg).data, atol=1e-5)
        for k in p:
            if k.endswith(".B"):
                p[k].data += 0.05
        adapted = model.forward(p, x, cfg).data
        merged = model.forward(lora.merge(p), x, cfg).data
    np.testing.assert_allclose(adapted, merged, atol=1e-4)
    assert not any(k.endswith(".A") for k in p)


def test_lora_trains_only_a_and_b():
    _, p, cfg = base.load_base(trainable=True)
    lora.attach(p, ("q", "v"), r=4)
    assert sft.trainable_params(p) == cfg.layers * 2 * (cfg.d * 4 + 4 * cfg.d)


def test_int4_round_trip_is_close_and_eight_times_smaller():
    w = np.random.default_rng(0).normal(0, 0.02, (64, 64)).astype(np.float32)
    q, s = quant.quantize(w)
    assert q.min() >= -8 and q.max() <= 7
    assert np.abs(quant.dequantize(q, s, w.shape) - w).max() <= np.abs(w).max() / 14 + 1e-6
    _, p, _ = base.load_base()
    info = quant.quantize_model(p)
    assert 6 < info["fp32_bytes"] / info["int4_bytes"] < 8


def test_a_short_fine_tune_beats_the_prompted_base():
    tok, p, cfg = base.load_base(trainable=True)
    pairs = tickets.make(200, "train")
    seen = tickets.make(80, "train", seed=7)
    before = router.accuracy(p, cfg, tok, seen)
    sft.sft(p, cfg, tok, pairs, steps=40, bs=16)
    assert router.accuracy(p, cfg, tok, seen) > before + 0.3


def test_shipped_router_routes_seen_wording():
    p, cfg = model.load(router.__file__.replace("router.py", "weights/router.npz"), trainable=False)
    tok = base.tokenizer()
    assert router.accuracy(p, cfg, tok, tickets.make(80, "train", seed=5)) > 0.95
