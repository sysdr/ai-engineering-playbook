import pathlib
from spoke_ops.canary import bucket, check, rollout, serve, worse
from spoke_ops.cli import ci
from spoke_ops.registry import Labels, load
import random


def test_registry_digest_changes_with_content():
    a, b = load("support", "v5"), load("support", "v7")
    assert a["digest"] != b["digest"] and b["model"] == "fast-2026-11"
    assert "45 days" in a["body"]


def test_bucket_is_stable():
    assert bucket("u123") == bucket("u123")
    assert 0 <= bucket("anyone") < 100


def test_offline_gate_passes_v7_and_fails_v6():
    assert ci("v5", "v7") == 0
    assert ci("v5", "v6") == 1


def test_worse_flags_a_real_jump_only():
    assert worse([True] * 30 + [False] * 70, [True] * 2 + [False] * 98)[0]
    assert not worse([True] * 2 + [False] * 98, [True] * 2 + [False] * 98)[0]


def test_canary_rolls_back_on_one_tenant(tmp_path: pathlib.Path):
    labels = Labels(tmp_path / "labels.json")
    log, result = rollout(labels)
    assert result == "rolled back" and labels.get()["production"] == "v5"
    assert any("urban-wheel" in a for a in log[-1][2])


def test_healthy_canary_has_no_alarms():
    rng = random.Random(0)
    same = [serve("v5", "spoke-chain", rng) for _ in range(3000)]
    assert check(same[:1500], same[1500:]) == []
