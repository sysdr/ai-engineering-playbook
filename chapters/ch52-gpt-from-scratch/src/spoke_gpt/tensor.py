"""Just enough automatic differentiation to train a transformer, in NumPy.

Each operation records how to send gradients back to its inputs. Calling
`loss.backward()` walks the graph in reverse. PyTorch does the same thing,
with far more operations and a GPU; the ideas are identical."""

from __future__ import annotations
import contextlib
import numpy as np

_GRAD = [True]


@contextlib.contextmanager
def no_grad():
    """Inference mode: build no graph, keep no intermediate values."""
    _GRAD.append(False)
    try:
        yield
    finally:
        _GRAD.pop()


DTYPE = np.float32  # tests switch to float64 for exact gradient checks


def _unbroadcast(g: np.ndarray, shape: tuple) -> np.ndarray:
    while g.ndim > len(shape):
        g = g.sum(axis=0)
    for i, n in enumerate(shape):
        if n == 1 and g.shape[i] != 1:
            g = g.sum(axis=i, keepdims=True)
    return g


class Tensor:
    def __init__(self, data, parents=(), backward=None, requires_grad=False):
        self.data = np.asarray(data, dtype=DTYPE)
        self.grad = None
        self.requires_grad = requires_grad or (_GRAD[-1] and any(p.requires_grad for p in parents))
        self._parents = parents if self.requires_grad else ()
        self._backward = backward if self.requires_grad else None

    shape = property(lambda self: self.data.shape)

    def __repr__(self):
        return f"Tensor(shape={self.shape}, requires_grad={self.requires_grad})"

    def _acc(self, g):
        if self.requires_grad:
            self.grad = g if self.grad is None else self.grad + g

    # ------------------------------------------------------------ arithmetic
    def __add__(self, other):
        other = other if isinstance(other, Tensor) else Tensor(other)
        out = Tensor(self.data + other.data, (self, other))

        def back(g):
            self._acc(_unbroadcast(g, self.shape))
            other._acc(_unbroadcast(g, other.shape))
        out._backward = back
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Tensor) else Tensor(other)
        out = Tensor(self.data * other.data, (self, other))

        def back(g):
            self._acc(_unbroadcast(g * other.data, self.shape))
            other._acc(_unbroadcast(g * self.data, other.shape))
        out._backward = back
        return out

    __radd__, __rmul__ = __add__, __mul__

    def __neg__(self):
        return self * -1.0

    def __sub__(self, other):
        return self + (-other if isinstance(other, Tensor) else Tensor(-np.asarray(other)))

    def __matmul__(self, other):
        out = Tensor(self.data @ other.data, (self, other))

        def back(g):
            a, b = self.data, other.data
            if self.requires_grad:
                self._acc(_unbroadcast(g @ np.swapaxes(b, -1, -2), a.shape))
            if not other.requires_grad:
                return
            if b.ndim == 2:  # a weight matrix: fold batch and time into one big matmul
                other._acc(a.reshape(-1, a.shape[-1]).T @ g.reshape(-1, g.shape[-1]))
            else:
                other._acc(_unbroadcast(np.swapaxes(a, -1, -2) @ g, b.shape))
        out._backward = back
        return out

    # ------------------------------------------------------------ shape
    def reshape(self, *shape):
        out = Tensor(self.data.reshape(*shape), (self,))
        out._backward = lambda g: self._acc(g.reshape(self.shape))
        return out

    def transpose(self, *axes):
        out = Tensor(self.data.transpose(*axes), (self,))
        out._backward = lambda g: self._acc(g.transpose(np.argsort(axes)))
        return out

    def __getitem__(self, idx):
        out = Tensor(self.data[idx], (self,))

        def back(g):
            full = np.zeros_like(self.data)
            np.add.at(full, idx, g)
            self._acc(full)
        out._backward = back
        return out

    def sum(self, axis=None, keepdims=False):
        out = Tensor(self.data.sum(axis=axis, keepdims=keepdims), (self,))

        def back(g):
            if axis is not None and not keepdims:
                g = np.expand_dims(g, axis)
            self._acc(np.broadcast_to(g, self.shape).copy())
        out._backward = back
        return out

    def mean(self, axis=None, keepdims=False):
        n = self.data.size if axis is None else self.shape[axis]
        return self.sum(axis, keepdims) * (1.0 / n)

    # ------------------------------------------------------------ autograd
    def backward(self):
        # Topological order with an explicit stack. A recursive inner function
        # would refer to itself, a reference cycle that keeps the whole graph
        # (every activation) alive until Python's cycle collector happens to run.
        order, seen, stack = [], set(), [(self, False)]
        while stack:
            t, done = stack.pop()
            if done:
                order.append(t)
            elif id(t) not in seen:
                seen.add(id(t))
                stack.append((t, True))
                stack.extend((p, False) for p in reversed(t._parents))
        self.grad = np.ones_like(self.data)
        for t in reversed(order):
            if t._backward is not None and t.grad is not None:
                t._backward(t.grad)


def param(*shape, scale=0.02, rng=None) -> Tensor:
    rng = rng or np.random.default_rng(0)
    return Tensor(rng.normal(0, scale, shape), requires_grad=True)


def concat(ts: list[Tensor], axis: int) -> Tensor:
    out = Tensor(np.concatenate([t.data for t in ts], axis=axis), tuple(ts))

    def back(g):
        edges = np.cumsum([t.shape[axis] for t in ts])[:-1]
        for t, part in zip(ts, np.split(g, edges, axis=axis)):
            t._acc(part)
    out._backward = back
    return out


# ---------------------------------------------------------------- fused ops
def embedding(table: Tensor, idx: np.ndarray) -> Tensor:
    out = Tensor(table.data[idx], (table,))

    def back(g):
        if table.requires_grad:
            full = np.zeros_like(table.data)
            np.add.at(full, idx, g)
            table._acc(full)
    out._backward = back
    return out


def gelu(x: Tensor) -> Tensor:
    c = np.sqrt(2 / np.pi)
    x2 = x.data * x.data
    u = c * x.data * (1 + 0.044715 * x2)
    t = np.tanh(u)
    out = Tensor(0.5 * x.data * (1 + t), (x,))

    def back(g):
        du = c * (1 + 3 * 0.044715 * x2)
        x._acc(g * (0.5 * (1 + t) + 0.5 * x.data * (1 - t * t) * du))
    out._backward = back
    return out


def softmax(x: Tensor, mask: np.ndarray | None = None) -> Tensor:
    z = x.data if mask is None else np.where(mask, x.data, -1e9)
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    p = e / e.sum(axis=-1, keepdims=True)
    out = Tensor(p, (x,))
    out._backward = lambda g: x._acc(p * (g - (g * p).sum(axis=-1, keepdims=True)))
    return out


def layernorm(x: Tensor, w: Tensor, b: Tensor, eps: float = 1e-5) -> Tensor:
    mu = x.data.mean(axis=-1, keepdims=True)
    var = x.data.var(axis=-1, keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xh = (x.data - mu) * inv
    out = Tensor(xh * w.data + b.data, (x, w, b))

    def back(g):
        w._acc(_unbroadcast(g * xh, w.shape))
        b._acc(_unbroadcast(g, b.shape))
        gx = g * w.data
        n = x.shape[-1]
        x._acc(inv / n * (n * gx - gx.sum(-1, keepdims=True) - xh * (gx * xh).sum(-1, keepdims=True)))
    out._backward = back
    return out


def log_softmax_np(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=-1, keepdims=True)
    return z - np.log(np.exp(z).sum(axis=-1, keepdims=True))


def token_logprobs(logits: Tensor, targets: np.ndarray) -> Tensor:
    """log p(target) at every position: the building block of every LM loss."""
    lp = log_softmax_np(logits.data)
    out = Tensor(np.take_along_axis(lp, targets[..., None], -1)[..., 0], (logits,))

    def back(g):
        p = np.exp(lp)
        onehot = np.zeros_like(p)
        np.put_along_axis(onehot, targets[..., None], 1.0, -1)
        logits._acc(g[..., None] * (onehot - p))
    out._backward = back
    return out


def cross_entropy(logits: Tensor, targets: np.ndarray, mask: np.ndarray | None = None) -> Tensor:
    """Mean negative log-likelihood over the positions where mask is 1."""
    lp = token_logprobs(logits, targets)
    m = np.ones(targets.shape, np.float32) if mask is None else mask.astype(np.float32)
    return (lp * Tensor(m)).sum() * (-1.0 / max(m.sum(), 1.0))


def soft_cross_entropy(logits: Tensor, probs: np.ndarray, mask: np.ndarray | None = None) -> Tensor:
    """Cross-entropy against a full distribution (distillation's soft targets)."""
    lp = log_softmax_np(logits.data)
    m = np.ones(probs.shape[:-1], np.float32) if mask is None else mask.astype(np.float32)
    n = max(m.sum(), 1.0)
    out = Tensor((-(probs * lp).sum(-1) * m).sum() / n, (logits,))
    out._backward = lambda g: logits._acc(g * m[..., None] * (np.exp(lp) - probs) / n)
    return out


def logsigmoid(x: Tensor) -> Tensor:
    out = Tensor(-np.logaddexp(0, -x.data), (x,))
    out._backward = lambda g: x._acc(g * (1 - 1 / (1 + np.exp(-x.data))))
    return out


def l2_normalize(x: Tensor, eps: float = 1e-8) -> Tensor:
    n = np.sqrt((x.data**2).sum(-1, keepdims=True)) + eps
    y = x.data / n
    out = Tensor(y, (x,))
    out._backward = lambda g: x._acc((g - y * (g * y).sum(-1, keepdims=True)) / n)
    return out


def exp(x: Tensor) -> Tensor:
    y = np.exp(x.data)
    out = Tensor(y, (x,))
    out._backward = lambda g: x._acc(g * y)
    return out
