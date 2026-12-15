"""spoke-tune: fine-tune SpokeGPT into Spoke's ticket router, four ways."""

from __future__ import annotations
import argparse
import io
import pathlib
import numpy as np
from spoke_gpt import base, model, train
from . import lora, quant, router, sft, tickets

ROUTER = pathlib.Path(__file__).parent / "weights" / "router.npz"


def _size(arrays: dict) -> int:
    buf = io.BytesIO()
    np.savez(buf, **arrays)
    return buf.tell()


def run(method: str, train_pairs, steps: int = 300):
    tok, p, cfg = base.load_base(trainable=(method == "full fine-tune"))
    info = {}
    if method.startswith("LoRA") or method.startswith("QLoRA"):
        if method.startswith("QLoRA"):
            info = quant.quantize_model(p)
        targets = ("q", "k", "v", "o", "fc", "proj") if "all" in method else ("q", "v")
        lora.attach(p, targets)
    secs = sft.sft(p, cfg, tok, train_pairs, steps=steps) if method != "prompted base" else 0.0
    n = sft.trainable_params(p)
    shipped = lora.adapter(p) if "LoRA" in method else {k: t.data for k, t in p.items()}
    return tok, p, cfg, n, _size(shipped) if method != "prompted base" else 0, secs, info


METHODS = ["prompted base", "full fine-tune", "LoRA r=4 (q, v)", "LoRA r=4 (all)", "QLoRA int4 (all)"]


def cmd_compare(a):
    train_pairs = tickets.make(a.n, "train")
    seen = tickets.make(400, "train", seed=99)  # training wording, new tickets
    new = tickets.make(400, "test")  # wording the model never saw
    _, val = base.tokens(base.tokenizer())
    print(f"{len(train_pairs)} training tickets; test: 400 seen-wording, 400 new-wording")
    print(f"{'method':<17} {'trained':>8} {'ships':>8} {'seen':>6} {'new':>6} {'help loss':>9} {'secs':>5}")
    for m in METHODS:
        tok, p, cfg, n, size, secs, info = run(m, train_pairs, a.steps)
        acc_s, acc_n = router.accuracy(p, cfg, tok, seen), router.accuracy(p, cfg, tok, new)
        lm = train.evaluate(p, cfg, val)  # (did it forget how the shop writes?)
        print(f"{m:<17} {n:>8,} {size / 1e3:>6.0f}KB {acc_s:>6.1%} {acc_n:>6.1%} {lm:>9.3f} {secs:>5.0f}",
              flush=True)
        if info:
            print(f"{'':<17} base weights {info['fp32_bytes'] / 1e3:.0f}KB fp32 -> "
                  f"{info['int4_bytes'] / 1e3:.0f}KB int4, worst error {info['max_rel_error']:.1%}")
        if m == "full fine-tune" and a.save:  # the best router on new wording ships
            model.save(p, cfg, ROUTER)


def cmd_route(a):
    p, cfg = model.load(ROUTER, trainable=False)
    tok = base.tokenizer()
    for t, intent in zip(a.tickets, router.classify(p, cfg, tok, a.tickets)):
        print(f"{intent:<9} {t}")


def cmd_examples(a):
    for t, i in tickets.make(a.n, a.split):
        print(f"{i:<9} {t}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-tune")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("compare")
    s.add_argument("--n", type=int, default=1600)
    s.add_argument("--steps", type=int, default=300)
    s.add_argument("--save", action="store_true")
    s = sub.add_parser("route"); s.add_argument("tickets", nargs="+")
    s = sub.add_parser("examples"); s.add_argument("--n", type=int, default=8)
    s.add_argument("--split", default="train")
    a = ap.parse_args(argv)
    {"compare": cmd_compare, "route": cmd_route, "examples": cmd_examples}[a.cmd](a)


if __name__ == "__main__":
    main()
