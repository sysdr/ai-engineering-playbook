"""spoke-serve: the three biggest serving wins, measured on SpokeGPT."""

from __future__ import annotations
import argparse
import time
import numpy as np
from spoke_gpt import base, model, train
from . import batching, kv, quantize

PROMPTS = ["Returns are free", "To book a repair,", "The Amp City 500", "Orders over $50",
           "Your warranty covers", "Spoke Club members", "If your chain skips", "We ship e-bike"]


def cmd_kv(a):
    tok, p, cfg = base.load_base()
    ids = tok.encode(a.prompt)
    t0 = time.perf_counter()
    slow = model.generate(p, cfg, ids, a.n, temperature=0)
    t1 = time.perf_counter()
    fast = kv.generate_cached(p, cfg, ids, a.n)
    t2 = time.perf_counter()
    print(tok.decode(fast))
    print(f"\nsame tokens: {slow == fast}")
    print(f"no cache:   {(t1 - t0) * 1e3 / a.n:6.2f} ms per token")
    print(f"with cache: {(t2 - t1) * 1e3 / a.n:6.2f} ms per token ({(t1 - t0) / (t2 - t1):.1f}x faster)")
    print(f"cache size at {cfg.ctx} tokens: {kv.cache_bytes(cfg, cfg.ctx) / 1e3:.0f} KB")


def cmd_batching(a):
    reqs = batching.workload(rate=a.rate)
    print(f"{len(reqs)} requests at {a.rate:g}/s; replies of 20 to 200 tokens")
    print(f"{'batching':<12} {'slots':>5} {'tokens/s':>9} {'p50 s':>6} {'p95 s':>6} {'p95 wait':>8}")
    for slots in (8, 32):
        for cont in (False, True):
            r = batching.report(batching.simulate(reqs, slots, cont))
            print(f"{'continuous' if cont else 'static':<12} {slots:>5} {r['tok_s']:>9.0f} "
                  f"{r['p50']:>6.2f} {r['p95']:>6.2f} {r['wait_p95']:>8.2f}")


def cmd_quantize(a):
    tok, ref, cfg = base.load_base()
    _, val = base.tokens(tok)
    want = [model.generate(ref, cfg, tok.encode(s), 20, temperature=0) for s in PROMPTS]
    print(f"{'weights':<8} {'stored':>8} {'held-out loss':>13} {'same next token':>15}")
    for name, bits in [("fp32", 32), ("int8", 8), ("int4", 4)]:
        _, p, _ = base.load_base()
        size = sum(t.data.size * 4 for t in p.values()) if bits == 32 else quantize.quantize_model(p, bits)
        got = [model.generate(p, cfg, tok.encode(s), 20, temperature=0) for s in PROMPTS]
        same = np.mean([x == y for w, g in zip(want, got) for x, y in zip(w, g)])
        print(f"{name:<8} {size / 1e3:>6.0f}KB {train.evaluate(p, cfg, val):>13.3f} {same:>15.0%}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-serve")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("kv"); s.add_argument("--prompt", default="To book a repair,")
    s.add_argument("--n", type=int, default=48)
    s = sub.add_parser("batching"); s.add_argument("--rate", type=float, default=8.0)
    sub.add_parser("quantize")
    a = ap.parse_args(argv)
    {"kv": cmd_kv, "batching": cmd_batching, "quantize": cmd_quantize}[a.cmd](a)


if __name__ == "__main__":
    main()
