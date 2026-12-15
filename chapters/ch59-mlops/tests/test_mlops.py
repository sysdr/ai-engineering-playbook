import numpy as np
from spoke_mlops import drift
from spoke_mlops.registry import Registry, promote
from spoke_mlops.tracker import Tracker, fingerprint


def test_tracker_records_data_hash_metrics_and_artifacts(tmp_path):
    tr = Tracker(str(tmp_path / "runs.db"))
    a = tr.start("a", {"T": 2}, ["ticket one", "ticket two"])
    tr.log(a, "accuracy", 0.5)
    tr.artifact(a, "w.npz", b"weights")
    tr.finish(a)
    b = tr.start("b", {"T": 4}, ["ticket one", "ticket two"])
    tr.log(b, "accuracy", 0.7)
    tr.finish(b)
    rows = tr.table("accuracy")
    assert [r[1] for r in rows] == ["b", "a"] and rows[0][3] == rows[1][3] == fingerprint(["ticket one", "ticket two"])
    assert tr.db.execute("select bytes from artifacts").fetchone()[0] == 7


def m(acc, per, ms):
    return {"accuracy": acc, "per_intent": per, "ms": ms}


def test_gate_promotes_archives_and_rejects(tmp_path):
    reg = Registry(str(tmp_path / "reg.db"))
    v1 = reg.register("router", "r1", m(0.55, [0.9, 0.2], 15.0))
    assert promote(reg, "router", v1) == {"first": True}
    v2 = reg.register("router", "r2", m(0.53, [0.6, 0.4], 0.2))  # an intent fell 30 points
    assert promote(reg, "router", v2)["every intent"] is False
    v3 = reg.register("router", "r3", m(0.50, [0.8, 0.3], 0.2))
    assert all(promote(reg, "router", v3).values())
    assert [s for _, s, _ in reg.history("router")] == ["archived", "rejected", "production"]


def test_psi_is_zero_for_the_same_mix_and_large_for_a_shift():
    a = np.array([100, 100, 100, 100.0])
    assert drift.psi(a, a) < 1e-9
    assert drift.psi(a, np.array([10, 10, 10, 370.0])) > 0.25
    assert drift.status(0.05) == "ok" and drift.status(0.3) == "ALERT"
