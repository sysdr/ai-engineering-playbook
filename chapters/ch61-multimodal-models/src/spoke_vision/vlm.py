"""A tiny vision-language model in the LLaVA style.

The image is cut into 16 patches. A small encoder turns each patch into a
vector the size of a token embedding, and those 16 "image tokens" go in
front of the text. The language model reads them like words."""

from __future__ import annotations
import numpy as np
from spoke_gpt.model import Config, forward
from spoke_gpt.tensor import Tensor, cross_entropy, gelu, no_grad, param, token_logprobs
from .images import LABELS, SIZE

PATCH = 8
N_PATCHES = (SIZE // PATCH) ** 2


def patches(imgs: np.ndarray) -> np.ndarray:
    """(B, 32, 32) -> (B, 16, 64): non-overlapping 8x8 tiles, flattened."""
    B = imgs.shape[0]
    g = SIZE // PATCH
    return imgs.reshape(B, g, PATCH, g, PATCH).transpose(0, 1, 3, 2, 4).reshape(B, g * g, PATCH * PATCH)


def new_encoder(d: int, seed: int = 61) -> dict:
    rng = np.random.default_rng(seed)
    return {"patch": param(PATCH * PATCH, d, scale=0.1, rng=rng), "pos": param(N_PATCHES, d, rng=rng),
            "proj": param(d, d, scale=0.1, rng=rng)}


# --8<-- [start:encode]
def encode(enc: dict, imgs: np.ndarray) -> Tensor:
    x = Tensor(patches(imgs)) @ enc["patch"] + enc["pos"]  # (1) each patch becomes a vector
    return gelu(x) @ enc["proj"]  # (2) the projector maps it into the LLM's token space


def lm_loss(p, enc, cfg: Config, imgs, X, Y, M) -> Tensor:
    img_tokens = encode(enc, imgs)
    logits = forward(p, X, cfg, prefix=img_tokens)  # (3) image tokens first, then the text
    return cross_entropy(logits[:, N_PATCHES:], Y, M)  # (4) loss only on the answer words
# --8<-- [end:encode]


PROMPT = " Photo shows:"


def text_arrays(tok, labels: list[str], ctx: int):
    X = np.zeros((len(labels), ctx), np.int64)
    Y, M = np.zeros_like(X), np.zeros(X.shape, np.float32)
    q = tok.encode(PROMPT)
    for i, l in enumerate(labels):
        a = tok.encode(f" {l}\n")
        ids = q + a
        n = len(ids) - 1
        X[i, :n], Y[i, :n] = ids[:-1], ids[1:]
        M[i, n - len(a):n] = 1
    return X, Y, M


def classify(p, enc, cfg, tok, imgs: np.ndarray, bs: int = 64) -> list[str]:
    ctx = cfg.ctx - N_PATCHES
    out = []
    with no_grad():
        for s in range(0, len(imgs), bs):
            batch = imgs[s:s + bs]
            score = np.zeros((len(batch), len(LABELS)))
            for j, l in enumerate(LABELS):
                X, Y, M = text_arrays(tok, [l] * len(batch), ctx)
                lp = token_logprobs(forward(p, X, cfg, prefix=encode(enc, batch))[:, N_PATCHES:], Y).data
                score[:, j] = (lp * M).sum(1)
            out += [LABELS[k] for k in score.argmax(1)]
    return out
