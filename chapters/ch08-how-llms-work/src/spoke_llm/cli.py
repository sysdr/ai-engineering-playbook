"""spoke-llm: look at tokens, attention weights and sampling settings on the shop's own text."""

from __future__ import annotations

import argparse

import numpy as np

from . import attention, corpus, sample, tokens


def cmd_tokenize(a):
    tok = tokens.shop_tokenizer()
    texts = a.text or ["My chain keeps falling off", "The Drift GRX costs $1,999.00", "SC-TR-4040",
                       "Mi cadena se sale constantemente", "我的链条总是掉"]
    print(f"tokenizer: byte-level BPE, 800 tokens, trained on {len(corpus.text()):,} characters "
          "of help and product pages")
    for t in texts:
        ids = tok.encode(t)
        print(f"{len(t):3d} chars {len(ids):3d} tokens  {t!r}")
        print("              " + " | ".join(sample.printable(p) for p in tok.pieces(t)))


def cmd_attention(a):
    words = ["my", "chain", "slips", "when", "it", "is", "wet"]
    _, w = attention.demo(words)
    print("row = the token doing the looking; columns = what it looks at (causal: only the past)")
    print("       " + "".join(f"{x:>7s}" for x in words))
    for x, row in zip(words, w):
        print(f"{x:>7s}" + "".join(f"{v:7.2f}" if v > 0 else "      ·" for v in row))


def cmd_generate(a):
    tok = tokens.shop_tokenizer()
    counts = sample.bigram_counts(tok.encode(corpus.text()), 800)
    settings = [("greedy", {"temperature": 0}), ("T=0.7", {"temperature": 0.7}),
                ("T=1.0", {"temperature": 1.0}), ("T=1.5", {"temperature": 1.5}),
                ("T=1.0 top-p 0.9", {"temperature": 1.0, "top_p": 0.9})]
    print(f"bigram model over {len(tok.encode(corpus.text())):,} tokens; prompt {a.prompt!r}")
    for name, kw in settings:
        outs = [sample.generate(tok, counts, a.prompt, 40, seed=s, **kw) for s in range(20)]
        distinct = np.mean([sample.distinct_ratio(o) for o in outs])
        junk = np.mean([sample.junk_share(o) for o in outs])
        print(f"{name:16s} distinct words {distinct:.2f}  broken chars {junk:5.1%}  "
              f"{sample.printable(outs[0])[:60]}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-llm")
    sub = p.add_subparsers(required=True)
    t = sub.add_parser("tokenize")
    t.add_argument("text", nargs="*")
    t.set_defaults(fn=cmd_tokenize)
    sub.add_parser("attention").set_defaults(fn=cmd_attention)
    g = sub.add_parser("generate")
    g.add_argument("--prompt", default="Your chain")
    g.set_defaults(fn=cmd_generate)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
