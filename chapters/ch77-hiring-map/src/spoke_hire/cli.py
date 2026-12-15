"""spoke-hire: map a job posting to your evidence and print a gap plan."""

from __future__ import annotations

import argparse
import pathlib

from .mapping import gap_plan, read_posting, readiness

POSTINGS = pathlib.Path(__file__).resolve().parents[2] / "postings"


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-hire")
    p.add_argument("posting", nargs="?", default="ai-engineer")
    a = p.parse_args(argv)
    path = pathlib.Path(a.posting)
    text = (path if path.exists() else POSTINGS / f"{a.posting}.txt").read_text()
    post = read_posting(text)
    print(text.splitlines()[0])
    print(f"must-have skills proven with evidence: {readiness(post):.0%}")
    for skill, st, todo in gap_plan(post):
        print(f"  {st:8s} {skill:23s} {todo}")


if __name__ == "__main__":
    main()
