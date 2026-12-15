"""spoke-spec: lint the spec, then measure prototypes against it."""

from __future__ import annotations

import argparse

from .run import run
from .spec import SPEC, lint


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-spec")
    p.add_argument("versions", nargs="*", default=["v0", "v1", "v2"])
    p.add_argument("--live", action="store_true")
    a = p.parse_args(argv)
    issues = lint(SPEC)
    print(f"spec: {len(SPEC)} requirements, {sum(len(r.cases) for r in SPEC)} cases, "
          + ("lint clean" if not issues else "; ".join(issues)))
    results = {v: run(v, a.live) for v in a.versions}
    print(f"  {'requirement':44s}" + "".join(f"{v:>7s}" for v in a.versions))
    for r in SPEC:
        cells = "".join(f"{results[v][r.id][0]:>5d}/{results[v][r.id][1]}" for v in a.versions)
        print(f"  {r.id} {r.says:41s}{cells}")
    n = sum(len(r.cases) for r in SPEC)
    totals = "".join(f"{sum(x[0] for x in results[v].values()):>5d}/{n}" for v in a.versions)
    print(f"  {'all cases':44s}{totals}")


if __name__ == "__main__":
    main()
