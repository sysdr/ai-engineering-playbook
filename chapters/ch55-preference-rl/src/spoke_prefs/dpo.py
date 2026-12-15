"""Direct Preference Optimization: make the chosen answer more likely than
the rejected one, measured against a frozen copy of the starting model."""

from __future__ import annotations
import time
import numpy as np
from spoke_gpt.model import forward
from spoke_gpt.tensor import Tensor, logsigmoid, no_grad, token_logprobs
from spoke_gpt.train import AdamW
from spoke_tune.router import build


def seq_logprob(p, cfg, X, Y, M) -> Tensor:
    """log p(answer | prompt): the answer tokens' log-probs, summed."""
    return (token_logprobs(forward(p, X, cfg), Y) * Tensor(M)).sum(axis=1)


# --8<-- [start:dpo]
def dpo_loss(p, ref, cfg, chosen, rejected, beta: float = 0.1) -> tuple[Tensor, float]:
    """chosen / rejected: (X, Y, M) arrays for the same prompts."""
    pc, pr = seq_logprob(p, cfg, *chosen), seq_logprob(p, cfg, *rejected)
    with no_grad():  # (1) the reference never moves
        rc, rr = seq_logprob(ref, cfg, *chosen).data, seq_logprob(ref, cfg, *rejected).data
    margin = (pc - Tensor(rc)) - (pr - Tensor(rr))  # (2) how much more we now prefer chosen
    loss = logsigmoid(margin * beta).mean() * -1.0  # (3) push the margin up, gently
    return loss, float((pc.data - rc).mean())  # (4) did chosen itself get likelier?
# --8<-- [end:dpo]


def train_dpo(p, ref, cfg, tok, triples, steps: int = 150, bs: int = 16, lr: float = 1e-4,
              beta: float = 0.1, seed: int = 55):
    """triples: (ticket, chosen intent, rejected intent). Returns the chosen-logprob trace."""
    rng, trace, t0 = np.random.default_rng(seed), [], time.time()
    C = build(tok, [(t, c) for t, c, _ in triples], cfg.ctx)
    R = build(tok, [(t, r) for t, _, r in triples], cfg.ctx)
    opt = AdamW([t for t in p.values() if t.requires_grad], lr=lr, wd=0.0)
    for _ in range(steps):
        i = rng.integers(0, len(triples), bs)
        loss, dchosen = dpo_loss(p, ref, cfg, [a[i] for a in C], [a[i] for a in R], beta)
        loss.backward()
        opt.step(lr)
        trace.append(dchosen)
    return trace, time.time() - t0
