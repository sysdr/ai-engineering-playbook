"""Staff edits as a feedback loop: frequent failures are found fast, rare ones linger."""

from __future__ import annotations

FAILURES = {   # share of conversations each failure mode affects in the pilot
    "misspelled part names": 0.020, "e-bike motor jobs missing": 0.015,
    "outdated prices": 0.015, "headset read as brakes": 0.010,
    "tubeless setups": 0.008, "kids' bike sizes": 0.005,
    "cargo bikes": 0.004, "messages not in English": 0.003,
}


# --8<-- [start:loop]
def weeks(n: int = 12, per_week: int = 300, captured: float = 0.10, needed: int = 3,
          release_every: int = 2, loop: bool = True) -> list[float]:
    seen = {m: 0.0 for m in FAILURES}
    found, fixed, out = set(), set(), []
    for w in range(1, n + 1):
        out.append(sum(s for m, s in FAILURES.items() if m not in fixed))
        if not loop:
            continue
        for m, share in FAILURES.items():
            seen[m] += per_week * share * captured                    # (1)
            if seen[m] >= needed:
                found.add(m)                                          # (2)
        if w % release_every == 0:
            fixed |= found                                            # (3)
    return out
# --8<-- [end:loop]
