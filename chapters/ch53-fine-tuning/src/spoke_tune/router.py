"""The ticket router as a language-model task: "Ticket: ...\\nIntent: refund".

Training teaches the model to write the intent. Classification scores each
of the eight intents as a continuation and picks the likeliest, so the
model can never answer with something that is not an intent."""

from __future__ import annotations
import numpy as np
from spoke_gpt.model import Config, forward
from spoke_gpt.tensor import no_grad, token_logprobs
from .tickets import INTENTS


def prompt(ticket: str) -> str:
    return f"Ticket: {ticket}\nIntent:"


def build(tok, pairs, ctx: int):
    """Token arrays x, y and a mask that is 1 only where y is an answer token."""
    X = np.zeros((len(pairs), ctx), np.int64)
    Y, M = np.zeros_like(X), np.zeros(X.shape, np.float32)
    for i, (ticket, intent) in enumerate(pairs):
        q, a = tok.encode(prompt(ticket)), tok.encode(f" {intent}\n")
        ids = (q + a)[-(ctx + 1):]
        n = len(ids) - 1
        X[i, :n], Y[i, :n] = ids[:-1], ids[1:]
        M[i, n - len(a):n] = 1  # (1) learn the answer, not the ticket
    return X, Y, M


def scores(p, cfg: Config, tok, tickets: list[str], bs: int = 64) -> np.ndarray:
    """(tickets, 8) log p(intent | ticket), summed over the intent's tokens."""
    pairs = [(t, i) for t in tickets for i in INTENTS]
    out = []
    with no_grad():
        for s in range(0, len(pairs), bs):
            X, Y, M = build(tok, pairs[s:s + bs], cfg.ctx)
            lp = token_logprobs(forward(p, X, cfg), Y).data
            out += list((lp * M).sum(1))
    return np.array(out).reshape(len(tickets), len(INTENTS))


def classify(p, cfg: Config, tok, tickets: list[str]) -> list[str]:
    return [INTENTS[b] for b in scores(p, cfg, tok, tickets).argmax(1)]


def accuracy(p, cfg, tok, pairs) -> float:
    pred = classify(p, cfg, tok, [t for t, _ in pairs])
    return float(np.mean([a == b for a, (_, b) in zip(pred, pairs)]))
