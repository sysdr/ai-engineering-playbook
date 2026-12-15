"""A GPT: token and position embeddings, a stack of transformer blocks, and
a head that scores every token in the vocabulary as the next one."""

from __future__ import annotations
import json
import pathlib
from dataclasses import asdict, dataclass
import numpy as np
from .tensor import Tensor, concat, embedding, gelu, layernorm, no_grad, param, softmax


@dataclass
class Config:
    vocab: int = 512
    ctx: int = 64  # tokens the model can see at once
    d: int = 64  # width of the residual stream
    heads: int = 4
    layers: int = 2
    positions: bool = True  # turned off in the lab to see what breaks


def init(cfg: Config, seed: int = 52) -> dict[str, Tensor]:
    rng = np.random.default_rng(seed)
    d, p = cfg.d, {}
    p["wte"] = param(cfg.vocab, d, rng=rng)
    p["wpe"] = param(cfg.ctx, d, rng=rng)
    for i in range(cfg.layers):
        for n in ("ln1", "ln2"):
            p[f"{i}.{n}.w"], p[f"{i}.{n}.b"] = Tensor(np.ones(d), requires_grad=True), param(d, scale=0, rng=rng)
        for n in ("q", "k", "v", "o"):
            p[f"{i}.{n}"] = param(d, d, rng=rng)
        p[f"{i}.fc"], p[f"{i}.fc.b"] = param(d, 4 * d, rng=rng), param(4 * d, scale=0, rng=rng)
        p[f"{i}.proj"], p[f"{i}.proj.b"] = param(4 * d, d, rng=rng), param(d, scale=0, rng=rng)
    p["lnf.w"], p["lnf.b"] = Tensor(np.ones(d), requires_grad=True), param(d, scale=0, rng=rng)
    return p


def linear(p: dict, name: str, x: Tensor) -> Tensor:
    """x @ W, plus a low-rank update if Chapter 53 attached one."""
    y = x @ p[name]
    if name + ".A" in p:
        y = y + (x @ p[name + ".A"]) @ p[name + ".B"] * p[name + ".scale"].data.item()
    return y


# --8<-- [start:block]
def block(p: dict, i: int, x: Tensor, cfg: Config, keep: dict | None = None) -> Tensor:
    B, T, d = x.shape
    H, hd = cfg.heads, d // cfg.heads
    h = layernorm(x, p[f"{i}.ln1.w"], p[f"{i}.ln1.b"])
    q, k, v = (linear(p, f"{i}.{n}", h).reshape(B, T, H, hd).transpose(0, 2, 1, 3)
               for n in "qkv")
    scores = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / np.sqrt(hd))  # (1) every token vs every token
    causal = np.tril(np.ones((T, T), bool))  # (2) no peeking at the future
    att = softmax(scores, mask=causal)
    if keep is not None:
        keep[f"att{i}"] = att.data
    y = (att @ v).transpose(0, 2, 1, 3).reshape(B, T, d)
    x = x + linear(p, f"{i}.o", y)  # (3) attention adds to the residual stream
    h = layernorm(x, p[f"{i}.ln2.w"], p[f"{i}.ln2.b"])
    m = gelu(linear(p, f"{i}.fc", h) + p[f"{i}.fc.b"])
    return x + linear(p, f"{i}.proj", m) + p[f"{i}.proj.b"]
# --8<-- [end:block]


def hidden(p: dict, idx: np.ndarray, cfg: Config, keep: dict | None = None,
           steer: dict | None = None, prefix: Tensor | None = None) -> Tensor:
    """idx: (batch, time) token ids -> final hidden states (batch, time, d).
    `keep` collects attention and residuals; `steer` adds a vector to a
    layer's output (Chapter 63); `prefix` puts image patches first (Chapter 61)."""
    x = embedding(p["wte"], idx)
    if prefix is not None:
        x = concat([prefix, x], axis=1)
    T = x.shape[1]
    if cfg.positions:
        x = x + p["wpe"][:T]
    for i in range(cfg.layers):
        x = block(p, i, x, cfg, keep)
        if steer and i in steer:
            x = x + steer[i]
        if keep is not None:
            keep[f"resid{i}"] = x.data
    return layernorm(x, p["lnf.w"], p["lnf.b"])


def forward(p: dict, idx: np.ndarray, cfg: Config, **kw) -> Tensor:
    """Logits (batch, time, vocab) for the next token at every position."""
    x = hidden(p, idx, cfg, **kw)
    return x @ p["wte"].transpose(1, 0)  # tied weights: the input table is reused as the output head


def generate(p: dict, cfg: Config, ids: list[int], n: int, temperature: float = 0.8,
             top_k: int = 20, seed: int = 0, stop: int | None = None, steer=None) -> list[int]:
    rng = np.random.default_rng(seed)
    ids = list(ids)
    with no_grad():
        for _ in range(n):
            logits = forward(p, np.array([ids[-cfg.ctx:]]), cfg, steer=steer).data[0, -1]
            if temperature == 0:
                nxt = int(logits.argmax())
            else:
                z = logits / temperature
                cut = np.sort(z)[-top_k]
                z = np.where(z < cut, -1e9, z)
                pr = np.exp(z - z.max())
                nxt = int(rng.choice(len(pr), p=pr / pr.sum()))
            ids.append(nxt)
            if stop is not None and nxt == stop:
                break
    return ids


def n_params(p: dict) -> int:
    return sum(t.data.size for k, t in p.items() if not k.endswith(".scale"))


def save(p: dict, cfg: Config, path: pathlib.Path):
    np.savez_compressed(path, cfg=json.dumps(asdict(cfg)), **{k: t.data for k, t in p.items()})


def load(path: pathlib.Path, trainable: bool = True) -> tuple[dict, Config]:
    z = np.load(path)
    cfg = Config(**json.loads(str(z["cfg"])))
    return {k: Tensor(z[k], requires_grad=trainable) for k in z.files if k != "cfg"}, cfg
