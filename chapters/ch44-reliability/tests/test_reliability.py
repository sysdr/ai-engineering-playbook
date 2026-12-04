import random
import pytest
from spoke_reliability.client import Breaker, Provider, ProviderError, backoff, day, with_retries
from spoke_reliability.runbook import RUNBOOK


def test_backoff_is_jittered_and_capped():
    rng = random.Random(0)
    xs = [backoff(10, rng) for _ in range(200)]
    assert max(xs) <= 8.0 and len(set(xs)) > 150


def test_retries_respect_the_deadline():
    p = Provider("down", outage=(0, 1e9), outage_fail=1.0, rng=random.Random(1))
    with pytest.raises(ProviderError) as e:
        with_retries(p, 0, random.Random(2), deadline_s=5)
    assert e.value.spent <= 5 + 8  # last backoff may run past, never another call


def test_breaker_opens_then_probes_once():
    b = Breaker(threshold=3, cooldown_s=10)
    for t in range(3):
        b.record(t, False)
    assert not b.allow(5)
    assert b.allow(13)  # the probe
    b.record(13, False)
    assert not b.allow(14)  # probe failed: open again


def test_full_strategy_shows_no_raw_errors_in_the_outage():
    out = day("full")[14 * 60 * 20: (14 * 60 + 25) * 20]
    assert sum(not o.ok and not o.degraded for o in out) == 0
    assert sum(o.ok for o in out) / len(out) > 0.98
    naive = day("naive")[14 * 60 * 20: (14 * 60 + 25) * 20]
    assert sum(o.ok for o in naive) / len(naive) < 0.6


def test_runbook_names_the_alarms_the_code_can_measure():
    for words in ("Answered rate", "p95", "breaker", "Backup provider"):
        assert words in RUNBOOK
