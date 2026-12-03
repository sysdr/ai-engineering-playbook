"""`spoke-capstone report` prints the Part III report card (add --no-answers to skip model calls)."""

import argparse
from .report import capstone, render


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-capstone")
    ap.add_argument("cmd", choices=["report"])
    ap.add_argument("--no-answers", action="store_true")
    a = ap.parse_args(argv)
    if a.no_answers:  # offline: the UI check streams from the demo stand-in
        from playbook import llm
        from spoke_web.app import stand_in

        with llm.use(llm.FakeLLM(stand_in)):
            rows = capstone(answer_questions=False)
    else:
        rows = capstone()
    print(render(rows))
    return 0 if all(ok for _, ok, _ in rows) else 1
