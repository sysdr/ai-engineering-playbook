"""`spoke-embed eval`: embed the help center and score search on 50 labeled questions."""

from __future__ import annotations
import argparse
import time
import numpy as np
from .corpus import load_corpus, load_questions
from .embedders import make_embedder
from .index import FlatIndex, IVFIndex, ann_recall
from .keyword import BM25
from .metrics import recall_at_k, mrr


def doc_text(d) -> str:
    return f"{d.title}\n{d.text}"


def run(embedder: str = "lsa", k: int = 10, public_only: bool = True) -> dict:
    docs = [d for d in load_corpus() if not public_only or d.audience == "public"]
    texts = [doc_text(d) for d in docs]
    ids = [d.id for d in docs]
    emb = make_embedder(embedder, texts)
    t0 = time.perf_counter()
    index = FlatIndex(emb.embed(texts), ids, emb.fingerprint)
    t_index = time.perf_counter() - t0
    qs = load_questions()
    gold = {q["id"]: set(q["gold"]) for q in qs}
    qv = emb.embed([q["question"] for q in qs])
    sem = {q["id"]: [i for i, _ in index.search(v, k)] for q, v in zip(qs, qv)}
    bm = BM25(texts, ids)
    kw = {q["id"]: [i for i, _ in bm.search(q["question"], k)] for q in qs}
    by_type = {}
    for t in sorted({q["type"] for q in qs}):
        sub = {q["id"]: gold[q["id"]] for q in qs if q["type"] == t}
        by_type[t] = (recall_at_k(sem, sub, k), recall_at_k(kw, sub, k))
    ivf = IVFIndex(index.vectors, ids, n_lists=8)
    return {
        "embedder": emb.fingerprint,
        "docs": len(docs),
        "index_s": t_index,
        "recall_sem": recall_at_k(sem, gold, k),
        "mrr_sem": mrr(sem, gold),
        "recall_kw": recall_at_k(kw, gold, k),
        "mrr_kw": mrr(kw, gold),
        "by_type": by_type,
        "ann": {p: ann_recall(index, ivf, qv, k, p) for p in (1, 2, 4, 8)},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-embed")
    ap.add_argument("cmd", choices=["eval"])
    ap.add_argument("--embedder", default="lsa", help="lsa | local | api:<model>")
    ap.add_argument("-k", type=int, default=10)
    a = ap.parse_args(argv)
    r = run(a.embedder, a.k)
    print(
        f"embedder {r['embedder']}  docs {r['docs']}  indexed in {r['index_s'] * 1000:.0f} ms"
    )
    print(f"{'search':<10}{'recall@' + str(a.k):>11}{'mrr':>8}")
    print(f"{'semantic':<10}{r['recall_sem']:>11.2f}{r['mrr_sem']:>8.2f}")
    print(f"{'keyword':<10}{r['recall_kw']:>11.2f}{r['mrr_kw']:>8.2f}")
    print("by query type (semantic / keyword):")
    for t, (s, kw) in r["by_type"].items():
        print(f"  {t:<10}{s:>6.2f} / {kw:.2f}")
    print(
        "IVF recall vs exact, by nprobe: "
        + "  ".join(f"{p}:{v:.2f}" for p, v in r["ann"].items())
    )
    passed = r["recall_sem"] >= 0.75
    print(
        "PASS" if passed else "NOT YET",
        f"(pass bar: semantic recall@{a.k} >= 0.75)",
    )
    return 0 if passed else 1
