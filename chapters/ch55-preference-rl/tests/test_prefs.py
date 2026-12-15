import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import Tensor
from spoke_tune import tickets
from spoke_tune.router import build
from spoke_prefs import cli, dpo, grpo


def test_feedback_wording_is_separate_from_train_and_test():
    fb = {t for t, _ in tickets.make(240, "feedback")}
    assert not fb & {t for t, _ in tickets.make(800, "train")}
    assert not fb & {t for t, _ in tickets.make(400, "test")}


def test_dpo_loss_starts_at_log_two_and_favours_chosen_after_steps():
    tok = base.tokenizer()
    p, ref, cfg = cli.load()
    fixes = cli.corrections(p, cfg, tok, n=80)[:24]
    C = build(tok, [(t, c) for t, c, _ in fixes], cfg.ctx)
    R = build(tok, [(t, r) for t, _, r in fixes], cfg.ctx)
    loss, d = dpo.dpo_loss(p, ref, cfg, C, R)
    assert abs(float(loss.data) - np.log(2)) < 1e-4 and abs(d) < 1e-4
    dpo.train_dpo(p, ref, cfg, tok, fixes, steps=20, bs=8)
    loss, _ = dpo.dpo_loss(p, ref, cfg, C, R)
    assert float(loss.data) < np.log(2) - 0.1


def test_reward_checks():
    tok = base.tokenizer()
    c = tok.encode(" refund\n")
    assert grpo.reward(tok, c, "refund") == 1.0
    assert grpo.reward(tok, c, "order") == 0.0
    assert grpo.reward(tok, c, "order", check="format") == 1.0
    assert grpo.reward(tok, tok.encode(" banana\n"), "order", check="format") == 0.0


def test_samples_stop_at_the_newline():
    tok = base.tokenizer()
    p, _, cfg = cli.load()
    nl = tok.encode("\n")[0]
    for c in grpo.sample(p, cfg, tok, "where is order SC-12345", 6, np.random.default_rng(0)):
        assert nl not in c[:-1] and len(c) <= 4


def test_a_format_only_check_pays_a_constant_answer_in_full():
    tok = base.tokenizer()
    always = tok.encode(" returns\n")
    pairs = tickets.make(80, "feedback")
    fmt = np.mean([grpo.reward(tok, always, i, check="format") for _, i in pairs])
    right = np.mean([grpo.reward(tok, always, i) for _, i in pairs])
    assert fmt == 1.0 and right == 1 / len(tickets.INTENTS)
