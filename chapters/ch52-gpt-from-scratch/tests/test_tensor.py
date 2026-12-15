"""Every op's backward pass agrees with finite differences."""
import numpy as np
import pytest
from spoke_gpt import tensor as T


@pytest.fixture(autouse=True)
def float64(monkeypatch):
    monkeypatch.setattr(T, "DTYPE", np.float64)


def check(f, *shapes, seed=0):
    rng = np.random.default_rng(seed)
    xs = [T.Tensor(rng.normal(size=s), requires_grad=True) for s in shapes]
    f(*xs).backward()
    for x in xs:
        num = np.zeros_like(x.data)
        for i in np.ndindex(x.shape):
            old = x.data[i]
            x.data[i] = old + 1e-5
            up = float(f(*xs).data)
            x.data[i] = old - 1e-5
            num[i] = (up - float(f(*xs).data)) / 2e-5
            x.data[i] = old
        np.testing.assert_allclose(x.grad, num, rtol=1e-4, atol=1e-6)


def loss(t):
    """A scalar that depends on every element differently."""
    w = np.random.default_rng(1).normal(size=t.shape)
    return (t * T.Tensor(w)).sum()


def test_matmul_with_batched_and_weight_operands():
    check(lambda a, b: loss(a @ b), (2, 3, 5), (5, 4))
    check(lambda a, b: loss(a @ b), (2, 3, 5), (2, 5, 4))


def test_shape_ops():
    check(lambda a: loss(a.reshape(2, 12).reshape(2, 3, 4)), (2, 3, 4))
    check(lambda a: loss(a.transpose(0, 2, 1).transpose(0, 2, 1)), (2, 3, 4))
    check(lambda a: (a[:, 1:] * a[:, 1:]).sum(), (2, 3, 4))
    check(lambda a, b: loss(T.concat([a, b], axis=1)), (2, 1, 4), (2, 2, 4))
    check(lambda a: (a.mean(axis=1) * a.mean(axis=1)).sum(), (2, 3, 4))


def test_fused_ops():
    mask = np.tril(np.ones((4, 4), bool))
    check(lambda a: loss(T.gelu(a)), (2, 3, 4))
    check(lambda a: (T.softmax(a, mask) * T.Tensor(np.arange(16.0).reshape(4, 4))).sum(), (2, 4, 4))
    check(lambda a, w, b: loss(T.layernorm(a, w, b)), (2, 3, 4), (4,), (4,))
    check(lambda a: loss(T.l2_normalize(a)), (2, 3, 4))
    check(lambda a: T.logsigmoid(a).sum(), (5,))
    check(lambda a: loss(T.exp(a)), (2, 3))


def test_losses():
    tgt = np.array([[0, 2, 1], [3, 3, 0]])
    mask = np.array([[1, 1, 0], [1, 0, 1]])
    probs = np.random.default_rng(2).dirichlet(np.ones(4), size=(2, 3))
    check(lambda z: T.cross_entropy(z, tgt, mask), (2, 3, 4))
    check(lambda z: T.soft_cross_entropy(z, probs, mask), (2, 3, 4))
    check(lambda z: T.token_logprobs(z, tgt).sum(), (2, 3, 4))


def test_embedding_accumulates_repeated_rows():
    idx = np.array([[0, 2, 2], [1, 0, 2]])
    check(lambda t: loss(T.embedding(t, idx)), (3, 4))


def test_no_grad_builds_no_graph():
    x = T.Tensor(np.ones(3), requires_grad=True)
    with T.no_grad():
        y = x * 2.0
    assert not y.requires_grad
