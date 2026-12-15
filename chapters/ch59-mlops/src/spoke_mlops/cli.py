"""spoke-mlops: the router's life after training, end to end."""

from __future__ import annotations
import argparse
import io
import pathlib
import shutil
import time
import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import no_grad
from spoke_tune import router, tickets
from spoke_tune.cli import ROUTER
from spoke_tune.tickets import INTENTS
from spoke_modeldata.synth import synthesize
from spoke_distill import distill, student
from . import drift
from .registry import Registry, promote
from .tracker import Tracker


def evaluate(predict, test) -> dict:
    texts = [t for t, _ in test]
    t0 = time.perf_counter()
    pred = predict(texts)
    ms = (time.perf_counter() - t0) / len(texts) * 1e3
    ok = np.array([p == y for p, (_, y) in zip(pred, test)])
    per = [ok[[y == i for _, y in test]].mean() for i in INTENTS]
    return {"accuracy": float(ok.mean()), "per_intent": [float(x) for x in per], "ms": ms}


def _worst(m) -> str:
    i = int(np.argmin(m["per_intent"]))
    return f"{INTENTS[i]} {m['per_intent'][i]:.0%}"


def cmd_demo(a):
    root = pathlib.Path(a.dir)
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    tr, reg = Tracker(str(root / "runs.db")), Registry(str(root / "registry.db"))
    tok = base.tokenizer()
    tp, tcfg = model.load(ROUTER, trainable=False)
    test = tickets.make(400, "test")
    v1 = reg.register("router", "ch53", evaluate(lambda x: router.classify(tp, tcfg, tok, x), test))
    promote(reg, "router", v1)
    labeled = tickets.make(1600, "train")
    pool = [t for t, _ in labeled] + [t for t, _ in synthesize(tickets.make(1600, "train", seed=57))]
    print("runs")
    print(f"  {'run':<8} {'name':<18} {'data':<12} {'accuracy':>8} {'worst intent':>12} {'ms':>6}")
    versions = []
    for name, T, soft in [("student-labels", 1.0, False), ("student-T1", 1.0, True),
                          ("student-T2", 2.0, True), ("student-T4", 4.0, True)]:
        X = [t for t, _ in labeled] if not soft else pool
        y = (np.array([INTENTS.index(i) for _, i in labeled]) if not soft
             else distill.teacher_probs(tp, tcfg, tok, pool, T=T))
        run = tr.start(name, {"T": T, "soft": soft, "steps": a.steps, "d": student.SMALL.d}, X)
        sp = student.new_student()
        distill.train_student(sp, student.SMALL, tok, X, y, soft=soft, T=T, steps=a.steps)
        m = evaluate(lambda x: student.predict(sp, student.SMALL, tok, x), test)
        tr.log(run, "accuracy", m["accuracy"])
        tr.log(run, "ms_per_ticket", m["ms"])
        for intent, v in zip(INTENTS, m["per_intent"]):
            tr.log(run, f"accuracy.{intent}", v)
        buf = io.BytesIO(); np.savez(buf, **{k: t.data for k, t in sp.items()})
        tr.artifact(run, "student.npz", buf.getvalue())
        tr.finish(run)
        versions.append((reg.register("router", run, m), name, sp))
        print(f"  {run:<8} {name:<18} {tr.db.execute('select data_hash from runs where id=?', (run,)).fetchone()[0]:<12}"
              f" {m['accuracy']:>8.1%} {_worst(m):>12} {m['ms']:>6.2f}", flush=True)
    print("\npromotion (production is v1, the Chapter 53 router)")
    best = max(versions, key=lambda v: reg.get("router", v[0])["accuracy"])
    for v, name, _ in [versions[0], best]:
        checks = promote(reg, "router", v)
        print(f"  v{v} {name:<16} " + "  ".join(f"{k} {'pass' if ok else 'FAIL'}" for k, ok in checks.items()))
        new, old = reg.get("router", v), reg.get("router", v1)
        drops = [f"{i} {o:.0%}->{n:.0%}" for i, n, o in zip(INTENTS, new["per_intent"], old["per_intent"]) if n < o - 0.25]
        if drops:
            print(f"  {'':<20}dropped: " + ", ".join(drops))
    for v, stage, note in reg.history("router"):
        print(f"  v{v}: {stage:<10} {note}")
    prod = reg.production("router")
    sp = next((sp for v, _, sp in versions if v == prod), None)
    if sp is None:  # the Chapter 53 router is still in production
        print(f"\nproduction: v{prod}, the Chapter 53 router")
        week(lambda x: _softmax(router.scores(tp, tcfg, tok, x)))
    else:
        week(lambda x: _softmax(student_logits(sp, tok, x)))


def _softmax(z):
    e = np.exp(z - z.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def student_logits(sp, tok, texts):
    with no_grad():
        return student.logits(sp, student.SMALL, *student.pad(tok, texts, student.SMALL.ctx)).data


def week(probs):
    """Seven days of traffic; a holiday shipping deadline on day 5 changes what people ask."""
    print("drift monitor (no labels used; accuracy shown only to check the monitor)")
    print(f"  {'day':<4} {'intent PSI':>10} {'confidence PSI':>14} {'low-conf':>8} {'status':<6} {'accuracy':>8}")
    edges = np.linspace(0, 1, 11)
    base_mix = base_conf = None
    for day in range(1, 8):
        traffic = tickets.make(300, "train", seed=100 + day)
        if day >= 5:  # deadline week: shipping questions in wording the model never saw
            traffic = traffic[:150] + [x for x in tickets.make(1200, "test", seed=day) if x[1] == "shipping"][:150]
        pr = probs([t for t, _ in traffic])
        mix = np.bincount(pr.argmax(1), minlength=len(INTENTS)).astype(float)
        conf = drift.histogram(pr.max(1), edges)
        if base_mix is None:
            base_mix, base_conf = mix, conf
        p_mix, p_conf = drift.psi(base_mix, mix), drift.psi(base_conf, conf)
        acc = np.mean([INTENTS[i] == y for i, (_, y) in zip(pr.argmax(1), traffic)])
        print(f"  {day:<4} {p_mix:>10.3f} {p_conf:>14.3f} {np.mean(pr.max(1) < 0.5):>8.0%} "
              f"{drift.status(max(p_mix, p_conf)):<6} {acc:>8.0%}", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-mlops")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("demo"); s.add_argument("--steps", type=int, default=400)
    s.add_argument("--dir", default=".spoke-mlops")
    a = ap.parse_args(argv)
    {"demo": cmd_demo}[a.cmd](a)


if __name__ == "__main__":
    main()
