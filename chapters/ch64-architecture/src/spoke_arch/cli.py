"""spoke-arch: size Spoke at 1M users, then review the v1 and v2 designs."""

from __future__ import annotations

import argparse

from . import load, review


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-arch")
    p.add_argument("--users", type=int, default=1_000_000)
    p.add_argument("--design", choices=["v1", "v2"], default="v1")
    a = p.parse_args(argv)
    t = load.Traffic(users=a.users)
    r = load.load(t)
    print(f"{a.users:,} monthly users -> {r['messages']:,.0f} messages a month")
    print(f"  average {r['avg_rps']:.1f} msg/s, busiest minute {r['peak_rps']:.1f} msg/s")
    for m, tpm in r["peak_tpm"].items():
        print(f"  peak {m:6s} {tpm:>12,.0f} tokens/min")
    print(f"  model cost ${r['cost_month']:,.0f} a month, ${r['cost_per_message'] * 1000:.2f} per 1,000 messages")
    print(f"  chain p95 {r['p95']:.2f}s; vector index {load.index_gb():.2f} GB")
    design = review.V1 if a.design == "v1" else review.v2()
    redaction = a.design == "v2"
    findings = review.review(design, r, redaction=redaction, eu_users=True)
    print(f"\nreview of {a.design}: {len(findings)} findings")
    for sev, msg in findings:
        print(f"  {sev:7s} {msg}")


if __name__ == "__main__":
    main()
