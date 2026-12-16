"""spoke-identity: run eight requests through three ways of giving an agent access."""

from __future__ import annotations

import argparse

from . import scenarios


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-identity")
    p.add_argument("--design", choices=[*scenarios.DESIGNS, "all"], default="all")
    a = p.parse_args(argv)
    designs = scenarios.DESIGNS if a.design == "all" else [a.design]
    for d in designs:
        rows = scenarios.run(d)
        wrong = sum(not r["right"] for r in rows)
        print(f"{d}: {len(rows) - wrong} of {len(rows)} decisions right")
        if a.design != "all":
            for r in rows:
                mark = "allow" if r["allowed"] else "deny "
                flag = "" if r["right"] else "   <- wrong"
                print(f"  {mark} {r['case']:28s} {r['why']}{flag}")


if __name__ == "__main__":
    main()
