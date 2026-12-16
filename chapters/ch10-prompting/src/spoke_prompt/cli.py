"""spoke-prompt: score prompt versions on the 30-case test set and show what each change fixed or broke."""

from __future__ import annotations

import argparse

from .score import by_kind, diff, score


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-prompt")
    p.add_argument("versions", nargs="*", default=["v1", "v2", "v3", "v5"])
    p.add_argument("--live", action="store_true")
    a = p.parse_args(argv)
    prev = None
    for v in a.versions:
        f = score(v, a.live)
        passed = sum(not x for x in f.values())
        kinds = "  ".join(f"{k} {ok}/{n}" for k, (ok, n) in by_kind(f).items())
        print(f"{v}: {passed}/30 pass   {kinds}")
        if prev:
            fixed, broken = diff(prev, f)
            print(f"    fixed {len(fixed)}, broke {len(broken)}"
                  + (f": {', '.join(broken[:4])} ({f[broken[0]][0]})" if broken else ""))
        prev = f


if __name__ == "__main__":
    main()
