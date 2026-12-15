"""The trained tokenizer and base model that later chapters build on."""

from __future__ import annotations
import pathlib
import numpy as np
from . import corpus, model
from .tokenizer import Tokenizer, train_bpe

WEIGHTS = pathlib.Path(__file__).parent / "weights"


def tokenizer(path: pathlib.Path = WEIGHTS / "tokenizer.json") -> Tokenizer:
    if not path.exists():
        Tokenizer(train_bpe(corpus.split()[0], 512)).save(path)
    return Tokenizer.load(path)


def tokens(tok: Tokenizer) -> tuple[np.ndarray, np.ndarray]:
    train, val = corpus.split()
    return np.array(tok.encode(train)), np.array(tok.encode(val))


def load_base(trainable: bool = False, path: pathlib.Path = WEIGHTS / "base.npz"):
    """(tokenizer, params, config) of SpokeGPT as Chapter 52 trained it."""
    p, cfg = model.load(path, trainable)
    return tokenizer(), p, cfg


def longest_copy(text: str, source: str, min_len: int = 8) -> str:
    """The longest stretch of `text` that appears word for word in `source`."""
    best, i = "", 0
    while i < len(text):
        j = i + max(len(best) + 1, min_len)
        while j <= len(text) and text[i:j] in source:
            best, j = text[i:j], j + 1
        i += 1
    return best
