"""spoke-embtune: is a tuned SpokeGPT a better search embedder?"""

from __future__ import annotations
import argparse
from spoke_embed.cli import doc_text
from spoke_embed.corpus import load_corpus, load_questions
from spoke_embed.embedders import make_embedder
from spoke_embed.keyword import BM25
import numpy as np
from spoke_gpt import base
from . import adapter, data, search, tune


def cmd_compare(a):
    tok = base.tokenizer()
    chunks, pairs = data.chunks(tok), data.pairs()
    qs = [q["question"] for q in load_questions()]
    docs = [d for d in load_corpus() if d.audience == "public"]
    print(f"{len(chunks)} chunks from {len(docs)} docs; {len(pairs)} training pairs; {len(qs)} test questions")
    texts, ids = [doc_text(d) for d in docs], [d.id for d in docs]
    bm = BM25(texts, ids)
    rows = {"BM25 (Ch 16)": [[i for i, _ in bm.search(q, len(ids))] for q in qs]}
    lsa = make_embedder("lsa", texts)
    dv = lsa.embed(texts)
    rows["LSA (Ch 16)"] = [[ids[j] for j in np.argsort(-(dv @ v))] for v in lsa.embed(qs)]
    pq = [q for q, _ in pairs]
    doc_of = np.array([ids.index(d) for _, d in pairs])
    for name, hard in [("LSA + query adapter", False)]:
        W = adapter.train_adapter(lsa.embed(pq), doc_of, dv, hard=hard, steps=a.steps)
        rows[name] = [[ids[j] for j in np.argsort(-(dv @ v))] for v in adapter.apply(W, lsa.embed(qs))]
    for name, steps, hard in [("SpokeGPT, untuned", 0, False), ("tuned, in-batch", a.steps, False),
                              ("tuned, + hard negs", a.steps, True)]:
        _, p, cfg = base.load_base(trainable=True)
        secs = tune.tune(p, cfg, tok, pairs, chunks, steps=steps, hard=hard) if steps else 0
        rows[name] = search.rank_docs(p, cfg, tok, chunks, qs)
        print(f"  ({name}: {secs:.0f} s)", flush=True)
    rows["hybrid: tuned + BM25"] = [search.rrf(x, y) for x, y in zip(rows["tuned, in-batch"], rows["BM25 (Ch 16)"])]
    print(f"{'search':<22} {'top-1':>6} {'top-3':>6} {'MRR':>6}")
    for name, ranked in rows.items():
        r1, r3, m = search.score(ranked)
        print(f"{name:<22} {r1:>6.0%} {r3:>6.0%} {m:>6.2f}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-embtune")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("compare"); s.add_argument("--steps", type=int, default=300)
    a = ap.parse_args(argv)
    {"compare": cmd_compare}[a.cmd](a)


if __name__ == "__main__":
    main()
