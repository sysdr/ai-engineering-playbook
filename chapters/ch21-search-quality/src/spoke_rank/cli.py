"""`spoke-rank eval`: nDCG@10 for hybrid search vs a learned ranker, 2-fold cross-validated."""

from __future__ import annotations
import argparse
import numpy as np
from spoke_embed.corpus import load_questions
from spoke_embed.metrics import ndcg_at_k
from spoke_rag.cli import build
from .judgments import judgment_list
from .ltr import FEATURES, features, train_pairwise
from .understand import Speller, expand


def evaluate(understand: bool = False) -> dict:
    r = build("structure", "hybrid")
    qs, J = load_questions(), judgment_list()
    sp = Speller(r.texts)
    data = []
    for q in qs:
        text = expand(sp.fix(q["question"])) if understand else q["question"]
        docs, X = features(r, text)
        data.append(
            (q["id"], docs, X, np.array([J[q["id"]].get(d, 0) for d in docs]))
        )
    base = np.mean([ndcg_at_k(docs, J[qid]) for qid, docs, _, _ in data])
    learned, weights = [], []
    for fold in (0, 1):  # train on half, test on the other half
        train = [x for i, x in enumerate(data) if i % 2 != fold]
        test = [x for i, x in enumerate(data) if i % 2 == fold]
        w = train_pairwise([X for _, _, X, _ in train], [y for *_, y in train])
        weights.append(w)
        for qid, docs, X, _ in test:
            order = np.argsort(-(X @ w))
            learned.append(ndcg_at_k([docs[i] for i in order], J[qid]))
    return {
        "hybrid": float(base),
        "learned": float(np.mean(learned)),
        "weights": np.mean(weights, axis=0),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-rank")
    ap.add_argument("cmd", choices=["eval"])
    ap.add_argument(
        "--understand",
        action="store_true",
        help="spell-fix and expand queries first",
    )
    a = ap.parse_args(argv)
    m = evaluate(a.understand)
    print(
        f"nDCG@10  hybrid {m['hybrid']:.3f}   learned ranker {m['learned']:.3f}   (held-out folds)"
    )
    print(
        "weights: "
        + "  ".join(f"{f}={w:+.2f}" for f, w in zip(FEATURES, m["weights"]))
    )
