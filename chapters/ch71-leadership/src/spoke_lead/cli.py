"""spoke-lead: the Part VII capstone report, and the platform proposal it supports."""

from __future__ import annotations

import argparse
import sys

from .proposal import render
from .report import report


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-lead")
    p.add_argument("what", choices=["report", "proposal"], nargs="?", default="report")
    a = p.parse_args(argv)
    if a.what == "proposal":
        print(render())
    else:
        sys.exit(0 if report() else 1)


if __name__ == "__main__":
    main()
