"""spoke-edge: export the router, then prove the browser copy agrees."""

from __future__ import annotations
import argparse
import gzip
import io
import json
import pathlib
import shutil
import subprocess
import numpy as np
from spoke_gpt import base
from spoke_tune import tickets
from spoke_distill import student
from .export import dequantized, export, load_student

WEB = pathlib.Path(__file__).parent / "web"


def build(out: pathlib.Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    doc = export(load_student(), out / "router.json")
    for f in ("router.js", "index.html"):
        shutil.copy(WEB / f, out / f)
    return doc


def run_js(out: pathlib.Path, texts: list[str]) -> dict:
    r = subprocess.run(["node", str(WEB / "check.js"), str(out / "router.json")], input=json.dumps(texts),
                       capture_output=True, text=True, timeout=300, check=True)
    return json.loads(r.stdout)


def cmd_export(a):
    out = pathlib.Path(a.out)
    doc = build(out)
    tok = base.tokenizer()
    test = tickets.make(400, "test")
    texts = [t for t, _ in test]
    acc = lambda p: np.mean([x == y for x, (_, y) in zip(student.predict(p, student.SMALL, tok, texts), test)])
    buf = io.BytesIO(); np.savez(buf, **{k: t.data for k, t in load_student().items()})
    raw = (out / "router.json").read_bytes()
    js = sum((out / f).stat().st_size for f in ("router.js", "index.html"))
    print(f"wrote {out}/ (router.json, router.js, index.html)")
    print(f"  float32 weights (npz):        {len(buf.getvalue()) / 1e3:6.1f} KB, accuracy {acc(load_student()):.1%}")
    print(f"  int8 + tokenizer (JSON):      {len(raw) / 1e3:6.1f} KB, accuracy {acc(dequantized(doc)):.1%}")
    print(f"  ... gzipped, as served:       {len(gzip.compress(raw)) / 1e3:6.1f} KB")
    print(f"  code (router.js, index.html): {js / 1e3:6.1f} KB")


def cmd_check(a):
    out = pathlib.Path(a.out)
    doc = build(out)
    tok = base.tokenizer()
    texts = [t for t, _ in tickets.make(a.n, "test")] + ["", "🚲 wheel bent!!", "x" * 400]
    py = student.predict(dequantized(doc), student.SMALL, tok, [t or " " for t in texts])
    js = run_js(out, texts)
    same = [p == r["intent"] for p, r, t in zip(py, js["results"], texts) if t]
    print(f"{len(same)} tickets: browser and Python agree on {np.mean(same):.1%}")
    print(f"browser engine: {js['ms']:.2f} ms per ticket (Node, one thread)")
    print(f"empty ticket -> {js['results'][-3]['intent']}; emoji ticket -> {js['results'][-2]['intent']}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-edge")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("export", "check"):
        s = sub.add_parser(name); s.add_argument("--out", default="dist")
        if name == "check":
            s.add_argument("--n", type=int, default=400)
    a = ap.parse_args(argv)
    {"export": cmd_export, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
