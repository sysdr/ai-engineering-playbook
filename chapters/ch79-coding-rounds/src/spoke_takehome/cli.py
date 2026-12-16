"""spoke-takehome: ask, evaluate, sweep the abstain threshold, check the submission."""

from __future__ import annotations

import argparse

from playbook import llm

from .evals import evaluate
from .index import BM25, load
from .service import answer, offline


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-takehome")
    p.add_argument("cmd", choices=["ask", "eval", "sweep", "check"], nargs="?", default="eval")
    p.add_argument("question", nargs="*")
    p.add_argument("--threshold", type=float, default=5.0)
    p.add_argument("--no-stemming", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "ask":
        docs = load()
        with llm.use(offline()):
            r = answer(" ".join(a.question), BM25(docs), docs, a.threshold)
        print(r.text)
        print("sources:", ", ".join(r.citations) or "none")
    elif a.cmd == "eval":
        for k, v in evaluate(a.threshold, not a.no_stemming).items():
            print(f"  {k:24s} {v:.0%}")
    elif a.cmd == "sweep":
        print("  threshold  hit@3  cited right  wrongly abstained  abstained out of scope")
        for t in (0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0):
            r = evaluate(t, not a.no_stemming)
            print(f"  {t:9.1f}  {r['hit@3']:5.0%}  {r['cited right']:11.0%}  "
                  f"{r['wrongly abstained']:17.0%}  {r['abstained out of scope']:22.0%}")
    else:
        from .check import main as check
        check()


if __name__ == "__main__":
    main()
