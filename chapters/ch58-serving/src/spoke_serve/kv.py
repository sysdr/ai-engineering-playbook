"""Decoding with a KV cache.

Without a cache, every new token re-runs attention over the whole text so
far. With one, each layer keeps the keys and values it already computed and
only the newest token is processed: same output, far less work."""

from __future__ import annotations
import numpy as np
from spoke_gpt.model import Config


def _ln(x, w, b):
    mu, var = x.mean(-1, keepdims=True), x.var(-1, keepdims=True)
    return (x - mu) / np.sqrt(var + 1e-5) * w + b


def _gelu(x):
    return 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x * x * x)))


def _w(p, k):
    return p[k].data


# --8<-- [start:kv]
def step(p, cfg: Config, token: int, pos: int, cache: list[dict]) -> np.ndarray:
    """Run one new token through the model; return its next-token logits."""
    H, hd = cfg.heads, cfg.d // cfg.heads
    x = _w(p, "wte")[token] + (_w(p, "wpe")[pos] if cfg.positions else 0)
    for i in range(cfg.layers):
        h = _ln(x, _w(p, f"{i}.ln1.w"), _w(p, f"{i}.ln1.b"))
        q, k, v = (h @ _w(p, f"{i}.{n}") for n in "qkv")
        c = cache[i]
        c["k"] = np.vstack([c["k"], k[None]]) if "k" in c else k[None]  # (1) append, never recompute
        c["v"] = np.vstack([c["v"], v[None]]) if "v" in c else v[None]
        K, V = c["k"].reshape(-1, H, hd), c["v"].reshape(-1, H, hd)
        att = np.einsum("hd,thd->ht", q.reshape(H, hd), K) / np.sqrt(hd)  # (2) one query, all past keys
        att = np.exp(att - att.max(1, keepdims=True))
        att /= att.sum(1, keepdims=True)
        x = x + np.einsum("ht,thd->hd", att, V).reshape(-1) @ _w(p, f"{i}.o")
        h = _ln(x, _w(p, f"{i}.ln2.w"), _w(p, f"{i}.ln2.b"))
        m = _gelu(h @ _w(p, f"{i}.fc") + _w(p, f"{i}.fc.b"))
        x = x + m @ _w(p, f"{i}.proj") + _w(p, f"{i}.proj.b")
    return _ln(x, _w(p, "lnf.w"), _w(p, "lnf.b")) @ _w(p, "wte").T
# --8<-- [end:kv]


def generate_cached(p, cfg: Config, ids: list[int], n: int) -> list[int]:
    """Greedy decoding with the cache (prompt + n tokens must fit in ctx)."""
    cache: list[dict] = [{} for _ in range(cfg.layers)]
    out = list(ids)
    for pos, t in enumerate(ids):  # prefill: fill the cache with the prompt
        logits = step(p, cfg, t, pos, cache)
    for _ in range(n):  # decode: one token at a time
        out.append(int(logits.argmax()))
        if len(out) >= cfg.ctx:
            break
        logits = step(p, cfg, out[-1], len(out) - 1, cache)
    return out


def cache_bytes(cfg: Config, tokens: int, bytes_per: int = 4) -> int:
    """Keys and values, every layer, every token."""
    return 2 * cfg.layers * tokens * cfg.d * bytes_per
