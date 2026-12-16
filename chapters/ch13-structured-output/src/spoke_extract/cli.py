"""spoke-extract: 40 supplier invoices through four extraction setups, then the refund tool."""

from __future__ import annotations

import argparse

from . import extract, refund


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-extract")
    p.add_argument("--live", action="store_true")
    a = p.parse_args(argv)
    print("40 invoices, 3 layouts; counts out of 40" + (" (live)" if a.live else " (simulated model)"))
    print(f"{'setup':26s} {'accepted':>8s} {'all fields right':>16s} {'wrong but accepted':>18s} "
          f"{'calls each':>10s}")
    for setup in ("parse once", "validate + repair", "validate + checks + repair", "strict + checks"):
        r = extract.score(setup, a.live)
        print(f"{setup:26s} {r['accepted'] * 40:8.0f} {r['correct'] * 40:16.0f} "
              f"{r['wrong_but_accepted'] * 40:18.0f} "
              f"{r['attempts']:10.2f}")
    ok, n = refund.score(a.live)
    print(f"\nrefund cases from Chapter 9, middle model + refund_quote tool: {ok}/{n} right")


if __name__ == "__main__":
    main()
