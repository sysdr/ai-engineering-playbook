"""spoke-interp: where in the router does the intent appear, and can we push it?"""

from __future__ import annotations
import argparse
import numpy as np
from spoke_gpt import base, model
from spoke_gpt.model import forward
from spoke_gpt.tensor import Tensor, no_grad, token_logprobs
from spoke_tune import tickets
from spoke_tune.cli import ROUTER
from spoke_tune.router import build
from spoke_tune.tickets import INTENTS
from . import probe


def cmd_probe(a):
    tok, bp, cfg = base.load_base()
    rp, _ = model.load(ROUTER, trainable=False)
    train, test = tickets.make(800, "train"), tickets.make(400, "test")
    ytr = np.array([INTENTS.index(i) for _, i in train])
    yte = np.array([INTENTS.index(i) for _, i in test])
    print("linear probe for the intent, trained on training wording, tested on new wording (chance 12.5%)")
    print(f"{'where':<11} {'base model':>10} {'router':>8} {'router, logit lens':>18}")
    rows = {}
    for name, p in [("base", bp), ("router", rp)]:
        rtr, rte = probe.residuals(p, cfg, tok, [t for t, _ in train]), probe.residuals(p, cfg, tok, [t for t, _ in test])
        for layer in rtr:
            W = probe.train_probe(rtr[layer], ytr)
            rows.setdefault(layer, {})[name] = probe.probe_accuracy(W, rte[layer], yte)
            if name == "router" and layer != "embedding":
                want = probe.first_tokens(tok)[yte]
                rows[layer]["lens"] = float(np.mean(probe.logit_lens(p, cfg, tok, rte[layer]) == want))
    for layer, r in rows.items():
        lens = f"{r['lens']:>18.1%}" if "lens" in r else f"{'':>18}"
        print(f"{layer:<11} {r['base']:>10.1%} {r['router']:>8.1%} {lens}")


def steered_scores(p, cfg, tok, texts, steer) -> np.ndarray:
    pairs = [(t, i) for t in texts for i in INTENTS]
    X, Y, M = build(tok, pairs, cfg.ctx)
    with no_grad():
        lp = token_logprobs(forward(p, X, cfg, steer=steer), Y).data
    return (lp * M).sum(1).reshape(len(texts), len(INTENTS))


def cmd_steer(a):
    tok = base.tokenizer()
    p, cfg = model.load(ROUTER, trainable=False)
    src = tickets.make(800, "train", seed=63)
    res = probe.residuals(p, cfg, tok, [t for t, _ in src])[f"layer {a.layer}"]
    pick = lambda intent: res[[i for i, (_, y) in enumerate(src) if y == intent]]
    v = probe.steering_vector(pick(a.to), pick(a.frm))
    targets = [t for t, y in tickets.make(400, "train", seed=7) if y == a.frm]
    print(f"steering {len(targets)} '{a.frm}' tickets toward '{a.to}' at layer {a.layer}")
    print(f"{'strength':>8} {a.frm:>9} {a.to:>9} {'other':>7}")
    for alpha in (0.0, 0.25, 0.5, 0.75, 1.0, 1.5):
        said = steered_scores(p, cfg, tok, targets, {a.layer: Tensor(v * alpha)}).argmax(1)
        f, t = np.mean(said == INTENTS.index(a.frm)), np.mean(said == INTENTS.index(a.to))
        print(f"{alpha:>8.2f} {f:>9.0%} {t:>9.0%} {1 - f - t:>7.0%}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-interp")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("probe")
    s = sub.add_parser("steer"); s.add_argument("--frm", default="order"); s.add_argument("--to", default="refund")
    s.add_argument("--layer", type=int, default=0)
    a = ap.parse_args(argv)
    {"probe": cmd_probe, "steer": cmd_steer}[a.cmd](a)


if __name__ == "__main__":
    main()
