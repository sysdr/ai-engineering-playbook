import numpy as np
import pytest

from spoke_digits import mlp


def test_backward_matches_numerical_gradients():
    rng = np.random.default_rng(0)
    X, y = rng.random((5, 64)), rng.integers(0, 10, 5)
    p = mlp.init((64, 8, 10))
    h, probs = mlp.forward(p, X)
    g = mlp.backward(p, X, y, h, probs)
    eps = 1e-6
    for k, idx in [("W1", (3, 2)), ("W2", (1, 7)), ("b1", (4,)), ("b2", (9,))]:
        q = {a: b.copy() for a, b in p.items()}
        q[k][idx] += eps
        up = mlp.loss_acc(q, X, y)[0]
        q[k][idx] -= 2 * eps
        down = mlp.loss_acc(q, X, y)[0]
        assert g[k][idx] == pytest.approx((up - down) / (2 * eps), rel=1e-4, abs=1e-8)


def test_training_reaches_95_percent_on_held_out_digits():
    tr, va, te = mlp.data()
    p, curve = mlp.train(tr, va)
    assert mlp.loss_acc(p, *te)[1] >= 0.95
    assert curve[-1][1] < curve[0][1]


def test_too_large_a_learning_rate_fails_to_learn():
    tr, va, te = mlp.data()
    p, _ = mlp.train(tr, va, lr=2.0)
    assert mlp.loss_acc(p, *te)[1] < 0.5


def test_tiny_training_set_memorizes():
    tr, va, te = mlp.data()
    few = (tr[0][:60], tr[1][:60])
    p, _ = mlp.train(few, va, epochs=300, patience=1000)
    assert mlp.loss_acc(p, *few)[1] == 1.0
    assert mlp.loss_acc(p, *te)[1] < 0.9


def test_torch_version_agrees_when_torch_is_installed():
    pytest.importorskip("torch")
    from spoke_digits.torch_mlp import train_torch
    tr, va, _ = mlp.data()
    assert train_torch(tr, va, epochs=20) > 0.93


def test_part_one_report_passes():
    from spoke_digits.report import report
    rows = report()
    assert all(ok for _, ok, _ in rows), rows
