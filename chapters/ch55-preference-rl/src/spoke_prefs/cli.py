"""spoke-prefs: fix the router's mistakes from staff corrections."""

from __future__ import annotations
import argparse
import copy
import numpy as np
from spoke_gpt import base, model
from spoke_tune import router, tickets
from spoke_tune.cli import ROUTER
from . import dpo, grpo
from .sft_only import train_sft


def load():
    p, cfg = model.load(ROUTER, trainable=True)
    ref, _ = model.load(ROUTER, trainable=False)
    return p, ref, cfg


def corrections(p, cfg, tok, n=240):
    """Tickets the router got wrong, with the staff's fix: (ticket, right, wrong)."""
    pairs = tickets.make(n, "feedback")
    pred = router.classify(p, cfg, tok, [t for t, _ in pairs])
    return [(t, i, w) for (t, i), w in zip(pairs, pred) if w != i]


def cmd_compare(a):
    tok = base.tokenizer()
    p0, _, cfg = load()
    fixes = corrections(p0, cfg, tok)
    fresh = tickets.make(400, "feedback", seed=99)  # the corrected wording, new tickets
    new = tickets.make(400, "test")  # wording nobody corrected
    print(f"{len(fixes)} corrections from 240 feedback tickets")
    print(f"{'method':<24} {'fixed wording':>13} {'new wording':>11} {'valid':>6} {'p(chosen)':>9} {'secs':>5}")
    notes = []
    for name in ["router as shipped", "SFT on the fixes", "DPO, beta 0.1",
                 "GRPO, checks correct", "GRPO, checks format"]:
        p, ref, _ = load()
        dchosen, secs = float("nan"), 0.0
        if name.startswith("SFT"):
            secs = train_sft(p, cfg, tok, [(t, c) for t, c, _ in fixes], steps=100)
        elif name.startswith("DPO"):
            trace, secs = dpo.train_dpo(p, ref, cfg, tok, fixes, steps=150, beta=0.1)
            dchosen = trace[-1]
        elif name.startswith("GRPO"):
            check = "correct" if "correct" in name else "format"
            rewards, secs = grpo.train_grpo(p, ref, cfg, tok, [(t, c) for t, c, _ in fixes],
                                            steps=300, check=check)
            notes.append(f"{name}: mean reward {np.mean(rewards[:50]):.0%} first 50 steps, "
                         f"{np.mean(rewards[-50:]):.0%} last 50")
        said = grpo.greedy(p, cfg, tok, [t for t, _ in new[:160]])
        valid = np.mean([s in tickets.INTENTS for s in said])
        ch = f"{dchosen:>+9.2f}" if dchosen == dchosen else f"{'':>9}"
        print(f"{name:<24} {router.accuracy(p, cfg, tok, fresh):>13.1%} "
              f"{router.accuracy(p, cfg, tok, new):>11.1%} {valid:>6.0%} {ch} {secs:>5.0f}", flush=True)
        if name.startswith("GRPO, checks format"):
            print(f"{'':<24} answers it gives: " + ", ".join(
                f"{k} {v}" for k, v in sorted(_count(said).items(), key=lambda x: -x[1])[:4]))
    for n in notes:
        print(n)


def _count(xs):
    out = {}
    for x in xs:
        out[x] = out.get(x, 0) + 1
    return out


def cmd_trace(a):
    """Watch DPO: the margin grows while chosen's own probability may fall."""
    tok = base.tokenizer()
    p, ref, cfg = load()
    trace, _ = dpo.train_dpo(p, ref, cfg, tok, corrections(p, cfg, tok), steps=a.steps, beta=a.beta, lr=a.lr)
    for s in list(range(0, a.steps, max(1, a.steps // 5))) + [a.steps - 1]:
        print(f"step {s:>4}  change in log p(chosen) {trace[s]:+.2f}")
    said = grpo.greedy(p, cfg, tok, [t for t, _ in tickets.make(160, "test")])
    print(f"answers that are a valid intent: {np.mean([x in tickets.INTENTS for x in said]):.0%}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-prefs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("compare")
    s = sub.add_parser("trace"); s.add_argument("--steps", type=int, default=150)
    s.add_argument("--beta", type=float, default=0.1)
    s.add_argument("--lr", type=float, default=1e-4)
    a = ap.parse_args(argv)
    {"compare": cmd_compare, "trace": cmd_trace}[a.cmd](a)


if __name__ == "__main__":
    main()
