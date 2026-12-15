"""GRPO: sample a group of answers per ticket, score each with a checker,
and push up the answers that beat their group's average.

No reward model and no value network: the group is its own baseline."""

from __future__ import annotations
import time
import numpy as np
from spoke_gpt.model import forward
from spoke_gpt.tensor import Tensor, exp, no_grad, token_logprobs
from spoke_gpt.train import AdamW
from spoke_tune.router import prompt
from spoke_tune.tickets import INTENTS


def sample(p, cfg, tok, ticket: str, k: int, rng, max_new: int = 4) -> list[list[int]]:
    """k completions of one ticket's prompt, each up to the first newline."""
    q = tok.encode(prompt(ticket))
    seqs, nl, done = [list(q) for _ in range(k)], tok.encode("\n")[0], [False] * k
    with no_grad():
        for _ in range(max_new):
            logits = forward(p, np.array([s[-cfg.ctx:] for s in seqs]), cfg).data[:, -1]
            pr = np.exp(logits - logits.max(1, keepdims=True))
            pr /= pr.sum(1, keepdims=True)
            for i, row in enumerate(pr):
                seqs[i].append(nl if done[i] else int(rng.choice(len(row), p=row)))
                done[i] = done[i] or seqs[i][-1] == nl
    out = []
    for s in seqs:
        c = s[len(q):]
        out.append(c[:c.index(nl) + 1] if nl in c else c)
    return out


def greedy(p, cfg, tok, tickets: list[str], max_new: int = 4) -> list[str]:
    from spoke_gpt.model import generate
    nl = tok.encode("\n")[0]
    outs = []
    for t in tickets:
        q = tok.encode(prompt(t))
        outs.append(answer(tok, generate(p, cfg, q, max_new, temperature=0, stop=nl)[len(q):]))
    return outs


def answer(tok, completion: list[int]) -> str:
    return tok.decode(completion).split("\n")[0].strip()


# --8<-- [start:reward]
def reward(tok, completion, intent: str, check: str = "correct") -> float:
    said = answer(tok, completion)
    if check == "format":  # (1) only checks the answer is *an* intent
        return float(said in INTENTS)
    return float(said == intent)  # (2) checks it is *the* intent
# --8<-- [end:reward]


def _arrays(tok, ticket, comps, ctx):
    q = tok.encode(prompt(ticket))
    X = np.zeros((len(comps), ctx), np.int64)
    Y, M = np.zeros_like(X), np.zeros(X.shape, np.float32)
    for i, c in enumerate(comps):
        ids = (q + c)[-(ctx + 1):]
        n = len(ids) - 1
        X[i, :n], Y[i, :n] = ids[:-1], ids[1:]
        M[i, n - len(c):n] = 1
    return X, Y, M


# --8<-- [start:grpo]
def grpo_step(p, ref, cfg, tok, ticket, intent, rng, k=8, beta=0.04, check="correct"):
    comps = sample(p, cfg, tok, ticket, k, rng)
    r = np.array([reward(tok, c, intent, check) for c in comps])
    adv = (r - r.mean()) / (r.std() + 1e-4)  # (1) better or worse than its own group
    X, Y, M = _arrays(tok, ticket, comps, cfg.ctx)
    lp = token_logprobs(forward(p, X, cfg), Y)
    with no_grad():
        lr = token_logprobs(forward(ref, X, cfg), Y).data
    kl = exp(Tensor(lr) - lp) - (Tensor(lr) - lp) - 1.0  # (2) how far from the reference
    per_token = lp * Tensor(adv[:, None]) - kl * beta  # (3) reward the good, stay close
    loss = (per_token * Tensor(M)).sum() * (-1.0 / M.sum())
    return loss, float(r.mean())
# --8<-- [end:grpo]


def train_grpo(p, ref, cfg, tok, pairs, steps: int = 300, k: int = 8, lr: float = 3e-4,
               check: str = "correct", seed: int = 55):
    rng, opt, rewards, t0 = np.random.default_rng(seed), None, [], time.time()
    opt = AdamW([t for t in p.values() if t.requires_grad], lr=lr, wd=0.0)
    for step in range(steps):
        ticket, intent = pairs[rng.integers(len(pairs))]
        loss, mean_r = grpo_step(p, ref, cfg, tok, ticket, intent, rng, k, check=check)
        if mean_r not in (0.0, 1.0):  # (all right or all wrong: nothing to learn from)
            loss.backward()
            opt.step(lr)
        rewards.append(mean_r)
    return rewards, time.time() - t0
