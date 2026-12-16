"""spoke-math: word-count search, softmax at three temperatures, and a line fit by gradient descent."""

from __future__ import annotations

import argparse

import numpy as np

from . import descent, softmax, vectors


def cmd_search(a):
    for name, score in vectors.rank(a.query, vectors.articles())[:3]:
        print(f"{score:.3f}  {name}")


def cmd_softmax(a):
    labels = ["refund", "returns", "order", "sizing"]
    logits = np.array([3.1, 2.2, 0.4, -1.0])
    print("intent scores:", dict(zip(labels, logits.tolist())))
    for t in (0.5, 1.0, 2.0):
        p = softmax.softmax(logits, t)
        cells = "  ".join(f"{lab} {v:.2f}" for lab, v in zip(labels, p))
        print(f"T={t:<4} {cells}   entropy {softmax.entropy_bits(p):.2f} bits")


def cmd_fit(a):
    x, y = descent.spend_by_orders()
    wc, bc = descent.closed_form(x, y)
    best = float(((wc * x + bc - y) ** 2).mean())
    print(f"{len(x)} customers; spend = w * orders + b")
    print(f"exact answer (least squares): w = ${wc:,.0f} per order, b = ${bc:,.0f}")
    print(f"{'learning rate':>13s} {'w':>9s} {'steps to within 0.1%':>21s}")
    for lr in (0.001, 0.01, 0.1, 1.1):
        w, _, h = descent.fit_line(x, y, lr=lr, steps=2000)
        s = next((i for i, v in enumerate(h) if v <= best * 1.001), None)
        if h[-1] > best * 10:
            print(f"{lr:>13} {'n/a':>9s} {'diverged':>21s}")
        else:
            print(f"{lr:>13} {w:>9,.0f} {s if s is not None else 'not yet':>21}")
    r = float(np.corrcoef(x, y)[0, 1])
    print(f"correlation {r:.2f}: order count explains {r * r:.0%} of the spread in spend")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-math")
    sub = p.add_subparsers(required=True)
    s = sub.add_parser("search", help="rank help articles by word-count cosine similarity")
    s.add_argument("query")
    s.set_defaults(fn=cmd_search)
    sub.add_parser("softmax", help="scores to probabilities at three temperatures").set_defaults(fn=cmd_softmax)
    sub.add_parser("fit", help="gradient descent versus the exact answer").set_defaults(fn=cmd_fit)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
