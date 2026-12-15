"""`spoke-rag eval`: the Chapter 19 lab report."""

from __future__ import annotations
import argparse
import json
import time
import numpy as np
from spoke_embed.corpus import load_corpus, load_questions
from spoke_embed.embedders import make_embedder
from .metrics import mrr, recall_at_k
from .rerank import CrossEncoderReranker, OverlapReranker
from .retrieve import Retriever, doc_ranking


def build(
    chunker="structure", search="hybrid", rerank=None, embedder="lsa", docs=None
) -> Retriever:
    docs = docs or load_corpus()
    rr = None
    r = Retriever(
        docs, lambda texts: make_embedder(embedder, texts), chunker, search
    )
    if rerank == "overlap":
        rr = OverlapReranker(r.keyword.idf)
    elif rerank == "cross":
        rr = CrossEncoderReranker()
    r.reranker = rr
    return r


def evaluate(r: Retriever, groups=("public",)) -> dict:
    qs = load_questions()
    gold = {q["id"]: set(q["gold"]) for q in qs}
    res5, res50, lat = {}, {}, []
    for q in qs:
        t = time.perf_counter()
        top, tr = r.retrieve(q["question"], list(groups), k=50)
        lat.append(time.perf_counter() - t)
        docs = doc_ranking(top)
        res5[q["id"]], res50[q["id"]] = docs[:5], docs
    return {
        "recall@5": recall_at_k(res5, gold, 5),
        "recall@50": recall_at_k(res50, gold, 50),
        "mrr": mrr(res5, gold),
        "p95_ms": float(np.percentile(lat, 95)) * 1000,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-rag")
    ap.add_argument("cmd", choices=["eval", "ask"])
    ap.add_argument("question", nargs="?")
    ap.add_argument(
        "--chunker", default="structure", choices=["fixed", "structure"]
    )
    ap.add_argument(
        "--search", default="hybrid", choices=["vector", "keyword", "hybrid"]
    )
    ap.add_argument("--rerank", choices=["overlap", "cross"])
    ap.add_argument("--embedder", default="lsa", help="lsa | local | api:<model>")
    ap.add_argument(
        "--all", action="store_true", help="run the four lab setups in a row"
    )
    a = ap.parse_args(argv)
    if a.cmd == "ask":
        from .answer import grounded_answer

        out = grounded_answer(
            a.question,
            build(a.chunker, a.search, a.rerank or "overlap", a.embedder),
            ["public"],
        )
        print(
            json.dumps({k: v for k, v in out.items() if k != "trace"}, indent=2)
        )
        return
    setups = (
        [
            ("fixed", "vector", None),
            ("structure", "vector", None),
            ("structure", "hybrid", None),
            ("structure", "hybrid", a.rerank or "overlap"),
        ]
        if a.all
        else [(a.chunker, a.search, a.rerank)]
    )
    print(f"{'setup':<30}{'recall@5':>9}{'recall@50':>10}{'mrr':>6}{'p95_ms':>8}")
    for ch, se, rr in setups:
        m = evaluate(build(ch, se, rr, a.embedder))
        name = f"{ch} + {se}" + (f" + {rr}" if rr else "")
        print(
            f"{name:<30}{m['recall@5']:>9.2f}{m['recall@50']:>10.2f}{m['mrr']:>6.2f}{m['p95_ms']:>8.1f}"
        )
