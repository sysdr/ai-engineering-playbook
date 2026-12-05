"""A canary release, simulated on Spoke traffic.

v7 swaps the model for a cheaper snapshot. It passes the offline gate: the
golden set has no order numbers in Urban Wheel's "UW-" format. In production,
Urban Wheel customers write them all the time, and the new model guesses
their order status instead of looking it up.
"""

from __future__ import annotations
import hashlib
import math
import random
from dataclasses import dataclass

STAGES = [5, 25, 50, 100]  # percent of traffic on the canary
PER_STAGE = 4000  # requests observed before deciding


@dataclass
class Outcome:
    version: str
    tenant: str
    guessed: bool  # answered an order question without calling order_status
    down: bool  # thumbs-down
    error: bool
    latency_ms: float
    cost: float


def bucket(user: str) -> int:
    """Same user, same version, every time: a stable hash, not random()."""
    return int(hashlib.sha256(user.encode()).hexdigest(), 16) % 100


def serve(version: str, tenant: str, rng: random.Random) -> Outcome:
    new = version == "v7"
    order_q = rng.random() < 0.35
    p_guess = 0.02 + (0.30 if new and tenant == "urban-wheel" else 0.0)
    guessed = order_q and rng.random() < p_guess
    return Outcome(version, tenant, guessed, rng.random() < (0.05 + 0.25 * guessed),
                   rng.random() < 0.004, rng.gauss(2400 if new else 3400, 500),
                   0.0042 if new else 0.0061)  # fmt: skip


# --8<-- [start:monitor]
def worse(c: list[bool], b: list[bool], margin: float = 0.005) -> tuple[bool, float]:
    """One-sided two-proportion z-test: is the canary's rate higher than the
    baseline's by more than the margin? Returns (alarm, z)."""
    pc, pb = sum(c) / len(c), sum(b) / len(b)
    pool = (sum(c) + sum(b)) / (len(c) + len(b))
    se = math.sqrt(pool * (1 - pool) * (1 / len(c) + 1 / len(b))) or 1e-9
    z = (pc - pb - margin) / se
    return z > 2.33, z  # (1) about 1% false alarms per check


GUARDS = {"guessed status": "guessed", "thumbs-down": "down", "errors": "error"}


def check(canary: list[Outcome], base: list[Outcome]) -> list[str]:
    alarms = []
    segments = [("all", canary, base)] + [  # (2) a small tenant can hide in the average
        (t, [o for o in canary if o.tenant == t], [o for o in base if o.tenant == t])
        for t in sorted({o.tenant for o in base})]
    for seg, c, b in segments:
        for name, attr in GUARDS.items():  # (3) guardrails, not just the goal metric
            if len(c) < 30:
                continue
            hit, z = worse([getattr(o, attr) for o in c], [getattr(o, attr) for o in b])
            if hit:
                rc = sum(getattr(o, attr) for o in c) / len(c)
                rb = sum(getattr(o, attr) for o in b) / len(b)
                alarms.append(f"{seg}: {name} {rc:.1%} vs {rb:.1%} (z={z:.1f})")
    return alarms
# --8<-- [end:monitor]


def rollout(labels, tenants=("spoke-chain", "hill-cycles", "urban-wheel"), weights=(6, 3, 2), seed=41):
    rng = random.Random(seed)
    log = []
    labels.set(canary="v7", canary_pct=STAGES[0])
    for pct in STAGES:
        labels.set(canary_pct=pct)
        seen = {"v5": [], "v7": []}
        for i in range(PER_STAGE):
            user = f"u{rng.randint(1, 50_000)}"
            v = labels.get()["canary"] if bucket(user) < pct else labels.get()["production"]
            seen[v].append(serve(v, rng.choices(tenants, weights)[0], rng))
        canary, base = seen["v7"], seen["v5"] or seen["v7"]
        alarms = check(canary, base) if pct < 100 else []
        log.append((pct, len(canary), alarms))
        if alarms:
            labels.set(canary=None, canary_pct=0)  # (4) rollback is a label move
            return log, "rolled back"
    labels.set(production="v7", canary=None, canary_pct=0)
    return log, "promoted"
