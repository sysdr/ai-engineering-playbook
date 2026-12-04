"""How many replicas, how many tokens per minute, and when a GPU pays.

Prices are list prices checked in December 2026; replace them with yours.
Throughput for a self-hosted model is an assumption until you load-test it."""

from __future__ import annotations
import math
import random

API_USD_PER_CONV = 6.73 / 1000  # Spoke after Ch. 42's levers
GPU_HOUR = {"dedicated H100": 3.00, "serverless H100": 4.29}  # rented; serverless per second
CONV_PER_GPU_HOUR = 2000  # small open model, load-tested; an assumption until you measure
OPS_USD_MONTH = {"dedicated H100": 3200, "serverless H100": 1600}  # people time, not hardware
COLD_START_S, KEEP_WARM_S = 40, 300


# --8<-- [start:capacity]
def replicas(peak_per_hour: float, turns: int = 4, seconds: float = 3.5,
             streams: int = 40, headroom: float = 2.0) -> tuple[int, float]:
    """Little's law: requests in flight = arrival rate x time each one takes."""
    in_flight = peak_per_hour * turns / 3600 * seconds
    return max(2, math.ceil(in_flight * headroom / streams)), in_flight  # (1) two, always


def tokens_per_minute(peak_per_hour: float, turns: int = 4, tokens: int = 2600) -> float:
    return peak_per_hour * turns * tokens / 60  # (2) the limit you hit first
# --8<-- [end:capacity]


def diurnal(month_convs: int, seed: int = 50):
    """Conversations per minute over 30 days: busy afternoons, quiet nights."""
    rng = random.Random(seed)
    shape = [0.2, 0.1, 0.1, 0.1, 0.2, 0.4, 0.8, 1.2, 1.5, 1.6, 1.7, 1.8,
             1.8, 1.7, 1.6, 1.6, 1.7, 1.8, 1.9, 1.7, 1.3, 0.9, 0.5, 0.3]  # fmt: skip
    per_min = month_convs / (30 * 24 * 60) / (sum(shape) / 24)
    for day in range(30):
        for h in range(24):
            for _ in range(60):
                lam = per_min * shape[h]
                yield sum(rng.random() < lam / 20 for _ in range(20)) if lam < 5 else round(rng.gauss(lam, lam**0.5))  # fmt: skip


# --8<-- [start:breakeven]
def monthly_cost(month_convs: int) -> dict[str, float]:
    gpu_seconds, warm_until, cold, peak = 0.0, -1, 0, 0
    for minute, n in enumerate(diurnal(month_convs)):
        now = minute * 60
        if n:
            cold += now > warm_until  # (1) a container had to start; that user waited
            warm_until = now + KEEP_WARM_S
        need = math.ceil(n / (CONV_PER_GPU_HOUR / 60)) if n else int(now < warm_until)
        gpu_seconds, peak = gpu_seconds + need * 60, max(peak, need)
    dedicated = (peak + 1) * GPU_HOUR["dedicated H100"] * 720  # (2) the peak plus a spare
    return {
        "API": month_convs * API_USD_PER_CONV,
        "dedicated H100": dedicated + OPS_USD_MONTH["dedicated H100"],
        "serverless H100": gpu_seconds / 3600 * GPU_HOUR["serverless H100"]
        + OPS_USD_MONTH["serverless H100"],
        "cold starts": cold,
        "GPUs": peak + 1,
    }
# --8<-- [end:breakeven]
