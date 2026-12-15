"""spoke-models report: the Level 5 capstone. One page on Spoke's own
models, rebuilt from the shipped weights in about a minute."""

from __future__ import annotations
import argparse
import gzip
import shutil
import tempfile
import time
import pathlib
import numpy as np
from spoke_gpt import base, model, train
from spoke_tune import router, tickets
from spoke_tune.cli import ROUTER
from spoke_tune.tickets import INTENTS
from spoke_distill import student
from spoke_serve import kv
from spoke_gpu import calc
from spoke_gpu.specs import GPUS, model as gpu_model
from spoke_edge import cli as edge
from spoke_edge.export import load_student


def _eval(predict, test):
    texts = [t for t, _ in test]
    t0 = time.perf_counter()
    pred = predict(texts)
    ms = (time.perf_counter() - t0) / len(texts) * 1e3
    ok = np.array([p == y for p, (_, y) in zip(pred, test)])
    return ok.mean(), [ok[[y == i for _, y in test]].mean() for i in INTENTS], ms


def report() -> list[tuple[str, str, bool]]:
    tok, bp, cfg = base.load_base()
    _, val = base.tokens(tok)
    loss = train.evaluate(bp, cfg, val)
    rp, rcfg = model.load(ROUTER, trainable=False)
    sp = load_student()
    test = tickets.make(400, "test")
    r_acc, r_int, r_ms = _eval(lambda x: router.classify(rp, rcfg, tok, x), test)
    s_acc, s_int, s_ms = _eval(lambda x: student.predict(sp, student.SMALL, tok, x), test)
    ids = tok.encode("To book a repair,")
    t0 = time.perf_counter(); slow = model.generate(bp, cfg, ids, 32, temperature=0)
    t1 = time.perf_counter(); fast = kv.generate_cached(bp, cfg, ids, 32); t2 = time.perf_counter()
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d)
        doc = edge.build(out)
        gz = len(gzip.compress((out / "router.json").read_bytes())) / 1e3
        parity = None
        if shutil.which("node"):
            texts = [t for t, _ in test[:80]]
            js = edge.run_js(out, texts)["results"]
            from spoke_edge.export import dequantized
            py = student.predict(dequantized(doc), student.SMALL, tok, texts)
            parity = np.mean([a == b["intent"] for a, b in zip(py, js)])
    drops = [i for i, s, r in zip(INTENTS, s_int, r_int) if s < r - 0.25]
    m8 = gpu_model("8B")
    plans = [(g.usd_hr * n / (calc.decode_tok_s(m8, g, n, 1.0, 40, 3300) * 3600) * 1e6, g.name, n)
             for g in GPUS if (n := calc.min_gpus(m8, g, 1.0, 40 * 3300))
             and calc.decode_tok_s(m8, g, n, 1.0, 40, 3300) / 40 >= 30]
    usd, gname, n = min(plans)
    return [
        ("SpokeGPT base (Ch 52)", f"{model.n_params(bp):,} params, held-out loss {loss:.2f} "
         f"(perplexity {np.exp(loss):.0f} of {cfg.vocab})", loss < 3.0),
        ("router, fine-tuned (Ch 53)", f"{r_acc:.1%} on new wording, {r_ms:.1f} ms/ticket", r_acc >= 0.5),
        ("student, distilled (Ch 57)", f"{s_acc:.1%}, {s_ms:.2f} ms/ticket ({r_ms / s_ms:.0f}x faster)",
         s_acc >= 0.4 and r_ms / s_ms >= 20),
        ("promotion gate (Ch 59)", "student blocked: " + ", ".join(drops) if drops else "student may replace router",
         True),
        ("KV cache (Ch 58)", f"same tokens: {slow == fast}, {(t1 - t0) / (t2 - t1):.1f}x faster", slow == fast),
        ("browser build (Ch 62)", f"{gz:.0f} KB gzipped, agrees with Python on "
         + (f"{parity:.0%}" if parity is not None else "n/a (no Node)"), parity in (None, 1.0)),
        ("self-host plan (Ch 60)", f"8B model, 40 chats: {n} x {gname}, ${usd:.2f} per M tokens", True),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-models")
    ap.add_argument("cmd", choices=["report"])
    ap.parse_args(argv)
    rows = report()
    print("Spoke v1.1: models in depth")
    for name, value, ok in rows:
        print(f"  {'PASS' if ok else 'FAIL'}  {name:<27} {value}")
    print(f"\n{sum(ok for *_, ok in rows)} of {len(rows)} checks pass")


if __name__ == "__main__":
    main()
