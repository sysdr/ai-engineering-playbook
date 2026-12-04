"""`spoke-tenants burst|costs|isolation`: the Chapter 45 lab, offline."""

from __future__ import annotations
import argparse
from .costs import month
from .isolation import ATTACKS, Session, leaks, make_search, model_choice, search_naive
from .limits import simulate


def burst():
    for fair in (False, True):
        print("per-tenant limits + fair share" if fair else "one shared queue (first come, first served)")
        print(f"  {'tenant':12} {'served':>7} {'timed out':>9} {'told busy':>9} {'p95 wait':>8}")
        for t, (st, waits) in simulate(fair).items():
            p95 = waits[int(0.95 * (len(waits) - 1))] if waits else 0
            print(f"  {t:12} {st['served']:>7,} {st['timed out']:>9,} {st['limited']:>9,} {p95:>7.1f}s")


def costs():
    print(f"{'tenant':12} {'direct':>8} {'shared':>7} {'total':>8} {'plan':>6} {'margin':>7}   (USD per month)")
    for t, direct, shared, total, plan, margin in month():
        print(f"{t:12} {direct:>8.0f} {shared:>7.0f} {total:>8.0f} {plan:>6.0f} {margin:>7.0%}")


def isolation():
    for own, msg in ATTACKS:
        naive = leaks(search_naive(msg, model_choice(msg, own)), own)
        scoped = leaks(make_search(Session(own))(msg), own)
        print(f"{own:12} {msg[:58]:58} naive leaks {naive or '-'}; scoped leaks {scoped or '-'}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-tenants")
    ap.add_argument("cmd", choices=["burst", "costs", "isolation"])
    a = ap.parse_args(argv)
    {"burst": burst, "costs": costs, "isolation": isolation}[a.cmd]()
