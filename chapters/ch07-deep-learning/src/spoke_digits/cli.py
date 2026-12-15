"""spoke-digits: train the digit reader, show its learning curve, or run the Part I report."""

from __future__ import annotations

import argparse

from sklearn.linear_model import LogisticRegression

from . import mlp
from .report import report


def cmd_train(a):
    tr, va, te = mlp.data()
    print(f"{len(tr[0])} train, {len(va[0])} validation, {len(te[0])} test images (8x8 pixels)")
    p, curve = mlp.train(tr, va, lr=a.lr, hidden=a.hidden)
    for epoch, trl, val, vacc in curve[:: max(1, len(curve) // 6)] + [curve[-1]]:
        print(f"epoch {epoch:3d}  train loss {trl:.3f}  val loss {val:.3f}  val acc {vacc:.1%}")
    loss, acc = mlp.loss_acc(p, *te)
    print(f"test accuracy {acc:.1%} (best epoch kept; stopped after {len(curve)} epochs)")
    lr = LogisticRegression(max_iter=2000).fit(*tr).score(*te)
    print(f"logistic regression on the same pixels: {lr:.1%}")
    few = (tr[0][:60], tr[1][:60])
    p, curve = mlp.train(few, va, epochs=300, patience=1000)
    print(f"trained on 60 images: train acc {mlp.loss_acc(p, *few)[1]:.0%}, "
          f"test acc {mlp.loss_acc(p, *te)[1]:.1%}  <- memorized, not learned")


def cmd_report(a):
    rows = report()
    width = max(len(r[0]) for r in rows)
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name:{width}s}  {detail}")
    print(f"Part I: {sum(r[1] for r in rows)}/{len(rows)} checks pass")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-digits")
    sub = p.add_subparsers(required=True)
    t = sub.add_parser("train")
    t.add_argument("--lr", type=float, default=0.1)
    t.add_argument("--hidden", type=int, default=64)
    t.set_defaults(fn=cmd_train)
    sub.add_parser("report", help="the Part I capstone report").set_defaults(fn=cmd_report)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
