import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import Tensor
from spoke_tune import tickets
from spoke_tune.cli import ROUTER
from spoke_tune.tickets import INTENTS
from spoke_interp import cli, probe, report


def test_probe_learns_a_linearly_separable_problem():
    rng = np.random.default_rng(0)
    y = np.arange(400) % len(INTENTS)
    X = rng.normal(size=(400, 16)) + np.eye(len(INTENTS), 16)[y] * 3 + 5  # offset tests the un-scaling
    W = probe.train_probe(X, y)
    assert probe.probe_accuracy(W, X, y) > 0.9


def test_router_layers_hold_more_intent_than_chance():
    tok = base.tokenizer()
    p, cfg = model.load(ROUTER, trainable=False)
    tr, te = tickets.make(240, "train"), tickets.make(120, "train", seed=8)
    a, b = probe.residuals(p, cfg, tok, [t for t, _ in tr]), probe.residuals(p, cfg, tok, [t for t, _ in te])
    ytr = np.array([INTENTS.index(i) for _, i in tr]); yte = np.array([INTENTS.index(i) for _, i in te])
    acc = probe.probe_accuracy(probe.train_probe(a["layer 1"], ytr), b["layer 1"], yte)
    assert acc > 0.8 and set(a) == {"embedding", "layer 0", "layer 1"}


def test_logit_lens_on_the_last_layer_matches_the_routers_first_token():
    tok = base.tokenizer()
    p, cfg = model.load(ROUTER, trainable=False)
    seen = tickets.make(40, "train", seed=4)
    r = probe.residuals(p, cfg, tok, [t for t, _ in seen])
    lens = probe.logit_lens(p, cfg, tok, r["layer 1"])
    want = probe.first_tokens(tok)[[INTENTS.index(i) for _, i in seen]]
    assert np.mean(lens == want) > 0.9


def test_a_zero_steering_vector_changes_nothing_and_a_strong_one_flips_the_route():
    tok = base.tokenizer()
    p, cfg = model.load(ROUTER, trainable=False)
    texts = ["where is order SC-12345?", "has order SC-54321 shipped yet"]
    zero = cli.steered_scores(p, cfg, tok, texts, {0: Tensor(np.zeros(cfg.d))})
    np.testing.assert_allclose(zero, cli.steered_scores(p, cfg, tok, texts, None), atol=1e-4)
    src = tickets.make(800, "train", seed=63)
    res = probe.residuals(p, cfg, tok, [t for t, _ in src])["layer 0"]
    v = probe.steering_vector(res[[y == "refund" for _, y in src]], res[[y == "order" for _, y in src]])
    said = cli.steered_scores(p, cfg, tok, texts, {0: Tensor(v * 1.0)}).argmax(1)
    assert all(INTENTS[s] != "order" for s in said)


def test_capstone_report_passes():
    rows = report.report()
    assert len(rows) == 7 and all(ok for *_, ok in rows)
