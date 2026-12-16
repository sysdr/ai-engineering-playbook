"""spoke-portfolio: lint the portfolio, then write a README featured for a posting."""

from __future__ import annotations

import argparse
import pathlib

from spoke_hire.cli import POSTINGS
from spoke_hire.mapping import read_posting

from .lint import feature, lint
from .manifest import PROJECTS
from .readme import render


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-portfolio")
    p.add_argument("cmd", choices=["lint", "readme"], nargs="?", default="lint")
    p.add_argument("--posting", default="ai-engineer")
    a = p.parse_args(argv)
    post = read_posting((POSTINGS / f"{a.posting}.txt").read_text())
    if a.cmd == "lint":
        for proj in PROJECTS:
            issues = lint(proj)
            print(f"  {'ok  ' if not issues else 'FIX '} {proj.name}")
            for i in issues:
                print(f"         {i}")
        ready = sum(not lint(x) for x in PROJECTS)
        print(f"{ready} of {len(PROJECTS)} ready")
        top = feature(PROJECTS, post["must"])
        print(f"featured for {a.posting}: " + ", ".join(x.name for x in top))
    else:
        print(render(PROJECTS, post["must"]), end="")


if __name__ == "__main__":
    main()
