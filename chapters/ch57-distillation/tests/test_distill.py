import pathlib
import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import Tensor
from spoke_tune import tickets
from spoke_tune.cli import ROUTER
from spoke_distill import distill, student

WEIGHTS = pathlib.Path(student.__file__).parent / "weights" / "student.npz"


def test_teacher_probs_are_distributions_and_temperature_softens_them():
    tok = base.tokenizer()
    p, cfg = model.load(ROUTER, trainable=False)
    t = [t for t, _ in tickets.make(16, "train")]
    sharp, soft = distill.teacher_probs(p, cfg, tok, t, T=1), distill.teacher_probs(p, cfg, tok, t, T=4)
    np.testing.assert_allclose(sharp.sum(1), 1, atol=1e-5)
    assert soft.max(1).mean() < sharp.max(1).mean()


def test_student_is_much_smaller_than_the_teacher():
    p, _ = model.load(ROUTER, trainable=False)
    assert student.n_params(student.new_student()) * 4 < model.n_params(p)


def test_soft_training_learns_a_learnable_mapping():
    tok = base.tokenizer()
    pairs = tickets.make(160, "train")
    probs = np.full((160, 8), 0.02)
    for k, (_, i) in enumerate(pairs):
        probs[k, tickets.INTENTS.index(i)] = 0.86
    p = student.new_student()
    distill.train_student(p, student.SMALL, tok, [t for t, _ in pairs], probs, soft=True, steps=150, bs=32)
    pred = student.predict(p, student.SMALL, tok, [t for t, _ in pairs])
    assert np.mean([a == b for a, (_, b) in zip(pred, pairs)]) > 0.8


def test_shipped_student_routes_seen_wording():
    z = np.load(WEIGHTS)
    p = {k: Tensor(z[k]) for k in z.files}
    tok = base.tokenizer()
    pairs = tickets.make(80, "train", seed=3)
    pred = student.predict(p, student.SMALL, tok, [t for t, _ in pairs])
    assert np.mean([a == b for a, (_, b) in zip(pred, pairs)]) > 0.9
