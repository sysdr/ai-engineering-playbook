"""spoke-modeldata: does better data beat more training?"""

from __future__ import annotations
import argparse
from spoke_gpt import base
from spoke_tune import router, tickets
from spoke_tune.cli import run
from . import contam, dedup, synth


def cmd_compare(a):
    orig = tickets.make(1600, "train")
    test = tickets.make(400, "test")
    syn = synth.synthesize(orig, per_ticket=1, model=a.model)
    both = orig + syn
    drop = dedup.near_duplicates([t for t, _ in both])
    deduped = [x for i, x in enumerate(both) if i not in drop]
    leak = tickets.make(200, "test", seed=7)  # test wording that slipped into training
    dirty = deduped + leak
    clean, removed = contam.decontaminate(dirty, [t for t, _ in test])
    caught = sum(x in leak for x in removed)
    clean2, removed2 = contam.fuzzy_decontaminate(clean, [t for t, _ in test])
    caught2 = sum(x in leak for x in removed2)
    print(f"near-duplicates dropped: {len(drop)} of {len(both)}; "
          f"decontamination removed {len(removed)} ({caught} of the {len(leak)} leaked)")
    print(f"fuzzy matching then removed {len(removed2)} more ({caught2} leaked)")
    print(f"{'training set':<30} {'tickets':>7} {'new wording':>11} {'secs':>5}")
    for name, pairs in [("original (Ch 53)", orig), ("+ synthetic rewrites", both),
                        ("+ near-duplicates removed", deduped), ("+ leaked test wording", dirty),
                        ("+ decontaminated (5-grams)", clean), ("+ fuzzy match too", clean2)]:
        tok, p, cfg, *_, secs, _ = run("full fine-tune", pairs, a.steps)
        print(f"{name:<30} {len(pairs):>7} {router.accuracy(p, cfg, tok, test):>11.1%} {secs:>5.0f}", flush=True)


def cmd_show(a):
    import random
    rng = random.Random(a.seed)
    for t, _ in tickets.make(a.n, "train"):
        print(f"{t}\n  -> {synth.vary(t, rng)}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-modeldata")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("compare"); s.add_argument("--steps", type=int, default=300)
    s.add_argument("--model", help="an LLM for rewrites, e.g. claude-haiku-5-5 (needs a key)")
    s = sub.add_parser("show"); s.add_argument("--n", type=int, default=5); s.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    {"compare": cmd_compare, "show": cmd_show}[a.cmd](a)


if __name__ == "__main__":
    main()
