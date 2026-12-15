"""spoke-vision: can SpokeGPT tell what is wrong with a wheel from a photo?"""

from __future__ import annotations
import argparse
import numpy as np
from spoke_gpt import base
from spoke_tune import lora
from . import images, train, vlm


def cmd_show(a):
    rng = np.random.default_rng(a.seed)
    for l in images.LABELS:
        print(f"{l}:\n{images.ascii_art(images.wheel(l, rng))}\n")


def cmd_compare(a):
    tr_x, tr_y = images.dataset(2000)
    te_x, te_y = images.dataset(400, seed=7)
    print(f"2000 training photos, 400 test photos, {len(images.LABELS)} labels")
    print(f"{'setup':<34} {'trainable':>9} {'accuracy':>8} {'secs':>5}")
    for name in ["untrained encoder", "encoder trained, LLM frozen", "encoder + LoRA on the LLM"]:
        tok, p, cfg = base.load_base(trainable=False)
        enc = vlm.new_encoder(cfg.d)
        if "LoRA" in name:
            lora.attach(p, ("q", "v", "fc"), r=4)
        secs = 0.0
        if "untrained" not in name:
            secs = train.train(p, enc, cfg, tok, tr_x, tr_y, steps=a.steps)
        n = sum(t.data.size for t in list(enc.values()) + list(p.values()) if t.requires_grad)
        pred = vlm.classify(p, enc, cfg, tok, te_x)
        acc = np.mean([x == y for x, y in zip(pred, te_y)])
        print(f"{name:<34} {n:>9,} {acc:>8.1%} {secs:>5.0f}", flush=True)
        if "LoRA" in name:
            print("\nconfusions (true -> said)")
            for t in images.LABELS:
                row = [sum(1 for x, y in zip(pred, te_y) if y == t and x == s) for s in images.LABELS]
                print(f"  {t:<13} " + " ".join(f"{c:>4}" for c in row))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-vision")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show"); s.add_argument("--seed", type=int, default=0)
    s = sub.add_parser("compare"); s.add_argument("--steps", type=int, default=400)
    a = ap.parse_args(argv)
    {"show": cmd_show, "compare": cmd_compare}[a.cmd](a)


if __name__ == "__main__":
    main()
