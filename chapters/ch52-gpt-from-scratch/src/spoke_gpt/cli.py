"""spoke-gpt: train, sample from and take apart a tiny GPT."""

from __future__ import annotations
import argparse
import dataclasses
import numpy as np
from . import base, corpus, model, train
from .tensor import no_grad


def cmd_tokenize(a):
    tok = base.tokenizer()
    pieces = tok.pieces(a.text)
    print("|".join(pieces))
    print(f"{len(a.text)} characters -> {len(pieces)} tokens ({len(a.text) / len(pieces):.1f} per token)")


def cmd_train(a):
    tok = base.tokenizer()
    tr, va = base.tokens(tok)
    cfg = model.Config(d=a.d, layers=a.layers, heads=a.heads, positions=not a.no_positions)
    p = model.init(cfg)
    print(f"{len(tr):,} training tokens, {len(va):,} held-out tokens, {model.n_params(p):,} parameters")
    print(f"{'step':>5} {'train loss':>10} {'held-out':>9} {'seconds':>8}")
    log = lambda r: print(f"{r[0]:>5} {r[1]:>10.3f} {r[2]:>9.3f} {r[3]:>8.0f}", flush=True)
    hist = train.pretrain(p, cfg, tr, va, steps=a.steps, on_log=log)
    best = min(hist, key=lambda r: r[2])
    print(f"kept step {best[0]}: held-out loss {best[2]:.3f} (perplexity {np.exp(best[2]):.1f})")
    if a.out:
        model.save(p, cfg, a.out)
        print(f"saved {a.out}")
    return hist


def cmd_sample(a):
    tok, p, cfg = base.load_base()
    out = model.generate(p, cfg, tok.encode(a.prompt), a.n, a.temperature, seed=a.seed)
    text = tok.decode(out)
    print(text)
    train_text = corpus.split()[0]
    copy = base.longest_copy(text[len(a.prompt):], train_text)
    print(f"\nlongest stretch copied word for word from training text: {len(copy)} characters")


def cmd_attention(a):
    tok, p, cfg = base.load_base()
    ids = tok.encode(a.text)
    keep = {}
    with no_grad():
        model.forward(p, np.array([ids]), cfg, keep=keep)
    att = keep[f"att{a.layer}"][0]  # (heads, T, T)
    pieces = [tok.decode([i]) for i in ids]
    print(f"what the last token {pieces[-1]!r} looks at, layer {a.layer}")
    for h in range(cfg.heads):
        top = np.argsort(att[h, -1])[::-1][:3]
        print(f"  head {h}: " + ", ".join(f"{pieces[j]!r} {att[h, -1, j]:.2f}" for j in top))


def cmd_ablate(a):
    tok = base.tokenizer()
    tr, va = base.tokens(tok)
    variants = {"baseline": ({}, 52), "baseline, new seed": ({}, 7), "no positions": ({"positions": False}, 52),
                "one head": ({"heads": 1}, 52), "one layer": ({"layers": 1}, 52)}
    print(f"{'variant':<19} {'params':>8} {'held-out':>9}")
    for name, (change, seed) in variants.items():
        cfg = dataclasses.replace(model.Config(), **change)
        p = model.init(cfg, seed)
        hist = train.pretrain(p, cfg, tr, va, steps=a.steps, seed=seed, on_log=lambda r: None)
        print(f"{name:<19} {model.n_params(p):>8,} {min(r[2] for r in hist):>9.3f}", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-gpt")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("tokenize"); s.add_argument("text")
    s = sub.add_parser("train")
    s.add_argument("--steps", type=int, default=600)
    s.add_argument("--d", type=int, default=64)
    s.add_argument("--layers", type=int, default=2)
    s.add_argument("--heads", type=int, default=4)
    s.add_argument("--no-positions", action="store_true")
    s.add_argument("--out")
    s = sub.add_parser("sample"); s.add_argument("prompt")
    s.add_argument("--n", type=int, default=60)
    s.add_argument("--temperature", type=float, default=0.8)
    s.add_argument("--seed", type=int, default=0)
    s = sub.add_parser("attention"); s.add_argument("text"); s.add_argument("--layer", type=int, default=1)
    s = sub.add_parser("ablate"); s.add_argument("--steps", type=int, default=600)
    a = ap.parse_args(argv)
    {"tokenize": cmd_tokenize, "train": cmd_train, "sample": cmd_sample,
     "attention": cmd_attention, "ablate": cmd_ablate}[a.cmd](a)


if __name__ == "__main__":
    main()
