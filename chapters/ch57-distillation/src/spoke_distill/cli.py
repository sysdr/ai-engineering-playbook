"""spoke-distill: a router 10x smaller and faster, and how much it keeps."""

from __future__ import annotations
import argparse
import io
import time
import numpy as np
from spoke_gpt import base, model
from spoke_tune import router, tickets
from spoke_tune.cli import ROUTER
from spoke_tune.tickets import INTENTS
from spoke_modeldata.synth import synthesize
from . import distill, student


def _kb(p) -> float:
    buf = io.BytesIO()
    np.savez(buf, **{k: t.data for k, t in p.items()})
    return buf.tell() / 1e3


def _ms(fn, tickets) -> float:
    t0 = time.perf_counter()
    fn(tickets)
    return (time.perf_counter() - t0) / len(tickets) * 1e3


def cmd_compare(a):
    tok = base.tokenizer()
    tp, tcfg = model.load(ROUTER, trainable=False)
    labeled = tickets.make(1600, "train")
    unlabeled = [t for t, _ in synthesize(tickets.make(1600, "train", seed=57))]  # traffic nobody labeled
    test = tickets.make(400, "test")
    tt = [t for t, _ in test]
    acc = lambda pred: np.mean([x == y for x, (_, y) in zip(pred, test)])
    print(f"{len(labeled)} labeled tickets, {len(unlabeled)} unlabeled; test on 400 new-wording tickets")
    print(f"{'model':<30} {'params':>7} {'size':>7} {'ms/ticket':>9} {'new wording':>11}")
    pred = router.classify(tp, tcfg, tok, tt)
    print(f"{'teacher: router (Ch 53)':<30} {model.n_params(tp):>7,} {_kb(tp):>5.0f}KB "
          f"{_ms(lambda x: router.classify(tp, tcfg, tok, x), tt):>9.2f} {acc(pred):>11.1%}", flush=True)
    pool = [t for t, _ in labeled] + unlabeled
    gold = np.array([INTENTS.index(i) for _, i in labeled])
    probs = distill.teacher_probs(tp, tcfg, tok, pool, T=a.T)
    for name, X, y, soft in [("student, true labels", [t for t, _ in labeled], gold, False),
                             ("student, teacher hard labels", pool, probs.argmax(1), False),
                             (f"student, teacher soft (T={a.T:g})", pool, probs, True)]:
        sp, cfg = student.new_student(), student.SMALL
        distill.train_student(sp, cfg, tok, X, y, soft=soft, T=a.T, steps=a.steps)
        pred = student.predict(sp, cfg, tok, tt)
        print(f"{name:<30} {student.n_params(sp):>7,} {_kb(sp):>5.0f}KB "
              f"{_ms(lambda x: student.predict(sp, cfg, tok, x), tt):>9.2f} {acc(pred):>11.1%}", flush=True)
        if soft and a.save:
            np.savez(student.__file__.replace("student.py", "weights/student.npz"),
                     **{k: t.data for k, t in sp.items()})


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-distill")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("compare"); s.add_argument("--steps", type=int, default=600)
    s.add_argument("--T", type=float, default=2.0); s.add_argument("--save", action="store_true")
    a = ap.parse_args(argv)
    {"compare": cmd_compare}[a.cmd](a)


if __name__ == "__main__":
    main()
