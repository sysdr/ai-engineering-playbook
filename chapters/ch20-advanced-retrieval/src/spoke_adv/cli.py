"""`spoke-adv eval`: each upgrade on the query slice it is meant to fix."""

from __future__ import annotations
import argparse
import json
from dataclasses import replace
from playbook.data import spoke_data
from spoke_embed.corpus import load_corpus, load_questions
from spoke_rag.cli import build
from spoke_rag.retrieve import doc_ranking
from .contextual import free_context
from .graph import EntityGraph


def set_recall(ranked: list[str], gold: list[str], k: int = 10) -> float:
    return len(set(ranked[:k]) & set(gold)) / len(gold)


def multihop_eval() -> dict:
    docs = load_corpus()
    qs = [
        json.loads(l)
        for l in (spoke_data() / "evals/multihop.jsonl").read_text().splitlines()
        if l.strip()
    ]
    r, g = build(docs=docs), EntityGraph(docs)
    base, graph = [], []
    for q in qs:
        seeds = doc_ranking(r.retrieve(q["question"], ["public"], k=50)[0])
        base.append(set_recall(seeds, q["gold"]))
        graph.append(set_recall(g.expand(q["question"], seeds), q["gold"]))
    return {"baseline": sum(base) / len(base), "graph": sum(graph) / len(graph)}


def contextual_eval() -> dict:
    from spoke_rag.cli import evaluate

    docs = load_corpus()
    plain = evaluate(build("structure", "vector", docs=docs))
    # prepend the free context to every chunk's indexed text
    r = build("structure", "vector", docs=docs)
    by_id = {d.id: d for d in docs}
    r.texts = [
        free_context(by_id[c.doc_id].title, c.heading, by_id[c.doc_id].text)
        + "\n"
        + c.text
        for c in r.chunks
    ]
    r.vectors = r.embedder.embed(r.texts)
    return {"plain": plain["recall@5"], "contextual": evaluate(r)["recall@5"]}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-adv")
    ap.add_argument("cmd", choices=["eval"])
    ap.parse_args(argv)
    m = multihop_eval()
    print(
        f"multi-document slice, set recall@10: baseline {m['baseline']:.2f}  graph {m['graph']:.2f}"
    )
    c = contextual_eval()
    print(
        f"all questions, recall@5 (vector only): plain {c['plain']:.2f}  free context {c['contextual']:.2f}"
    )
