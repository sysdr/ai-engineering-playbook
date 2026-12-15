"""spoke-tool: look up products. Human output by default, JSON with --json, honest exit codes."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import asdict

from . import catalog
from .settings import Settings, SettingsError

# --8<-- [start:cli]
OK, NOT_FOUND, BAD_CONFIG = 0, 1, 2  # (1) scripts and CI read these


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="spoke-tool", description="Spoke & Chain catalog lookups")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("price", help="price of one product").add_argument("sku")
    sub.add_parser("search", help="find products by name or category").add_argument("term")
    a = p.parse_args(argv)
    try:
        s = Settings.from_env()
    except SettingsError as e:
        print(f"config error: {e}", file=sys.stderr)  # (2) errors to stderr, data to stdout
        return BAD_CONFIG
    logging.basicConfig(
        level=s.log_level, stream=sys.stderr, format="%(levelname)s %(name)s %(message)s"
    )
    with catalog.connect(s) as con:
        try:
            if a.cmd == "price":
                found = [catalog.get(con, a.sku)]
            else:
                found = catalog.search(con, a.term, s.max_results)
        except catalog.NotFound:
            print(f"no product with SKU {a.sku}", file=sys.stderr)
            return NOT_FOUND
    if a.json:
        print(json.dumps([asdict(x) for x in found]))
    else:
        for x in found:
            print(f"{x.sku:24s} {x.name:24s} {s.currency} {x.price_usd:>9,.2f}")
    return OK


# --8<-- [end:cli]


if __name__ == "__main__":
    sys.exit(main())


def run() -> None:
    """Console-script entry point: turn main()'s return value into the process exit code."""
    sys.exit(main())
