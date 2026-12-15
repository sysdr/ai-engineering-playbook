"""The statistics an AI feature experiment needs, in plain Python."""

from __future__ import annotations
import hashlib
import math
import random


def arm(user: str, experiment: str, split: float = 0.5) -> str:
    """Sticky assignment: a hash of user and experiment, so the same customer
    always sees the same version, and experiments do not share buckets."""
    h = int(hashlib.sha256(f"{experiment}:{user}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "B" if h < split else "A"


def z_two_props(xa: int, na: int, xb: int, nb: int) -> float:
    p = (xa + xb) / (na + nb)
    se = math.sqrt(p * (1 - p) * (1 / na + 1 / nb)) or 1e-12
    return (xb / nb - xa / na) / se


def srm(na: int, nb: int, split: float = 0.5) -> float:
    """Sample ratio mismatch: chi-square for the observed split. Above 10.8
    (p < 0.001), the assignment or the logging is broken; stop and look."""
    n = na + nb
    ea, eb = n * (1 - split), n * split
    return (na - ea) ** 2 / ea + (nb - eb) ** 2 / eb


# --8<-- [start:power]
def sample_size(p: float, mde: float, z_alpha: float = 1.96, z_power: float = 0.84) -> int:
    """Conversations per arm to detect an absolute lift of `mde` on a rate `p`
    with 5% false positives and 80% power."""
    q = p + mde
    var = p * (1 - p) + q * (1 - q)
    return math.ceil((z_alpha + z_power) ** 2 * var / mde**2)


OBF_5 = [4.56, 3.23, 2.63, 2.28, 2.04]  # O'Brien-Fleming bounds, 5 looks, 5% two-sided


def decide(looks: list[tuple[int, int, int, int]], bounds=OBF_5) -> tuple[str, int]:
    """Group sequential test: at look k, stop only if |z| passes bound k.
    Early looks need overwhelming evidence; the last needs about the usual."""
    for k, (xa, na, xb, nb) in enumerate(looks):
        z = z_two_props(xa, na, xb, nb)
        if abs(z) >= bounds[k]:
            return ("B wins" if z > 0 else "A wins"), k + 1
    return "no difference", len(looks)
# --8<-- [end:power]


def peeking_false_positives(trials: int = 2000, days: int = 14, per_day: int = 400, p: float = 0.62, seed: int = 46):
    """A/A tests (no real difference). Count how often each habit declares a winner."""
    rng = random.Random(seed)
    daily = fixed = seq = 0
    for _ in range(trials):
        xa = xb = na = nb = 0
        looks, stopped = [], False
        for d in range(1, days + 1):
            a = rng.binomialvariate(per_day, 0.5)
            na, nb = na + a, nb + per_day - a
            xa, xb = xa + rng.binomialvariate(a, p), xb + rng.binomialvariate(per_day - a, p)
            if not stopped and abs(z_two_props(xa, na, xb, nb)) >= 1.96:
                stopped = True  # the "check every morning" habit
            if d % (days // 5 or 1) == 0 and len(looks) < 5:
                looks.append((xa, na, xb, nb))
        daily += stopped
        fixed += abs(z_two_props(xa, na, xb, nb)) >= 1.96
        seq += decide(looks)[0] != "no difference"
    return daily / trials, fixed / trials, seq / trials
