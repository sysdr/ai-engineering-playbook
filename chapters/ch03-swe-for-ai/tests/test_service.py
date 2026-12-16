import asyncio
import random
import time

import pytest
from fastapi.testclient import TestClient

from playbook import llm
from spoke_service.app import create_app
from spoke_service.calls import ModelUnavailable, TransientError, call_with_retry
from spoke_service.drafts import check_draft, draft_reply
from spoke_service.flaky import BAD, GOOD, FlakyModel
from spoke_service.jobs import JobQueue, QueueFull


def test_retry_recovers_from_transient_errors_and_timeouts():
    calls = []

    async def fn():
        calls.append(1)
        if len(calls) == 1:
            raise TransientError("529")
        if len(calls) == 2:
            await asyncio.sleep(1)          # hangs past the deadline
        return "ok"

    out = asyncio.run(call_with_retry(fn, timeout=0.05, attempts=3, base_delay=0.001,
                                      rng=random.Random(0)))
    assert out == "ok" and len(calls) == 3


def test_retry_gives_up_with_a_clear_error_and_does_not_retry_bugs():
    async def overloaded():
        raise TransientError("529")

    with pytest.raises(ModelUnavailable, match="3 attempts"):
        asyncio.run(call_with_retry(overloaded, attempts=3, base_delay=0.001))

    calls = []

    async def bug():
        calls.append(1)
        raise KeyError("prompt_template")

    with pytest.raises(KeyError):
        asyncio.run(call_with_retry(bug, attempts=3, base_delay=0.001))
    assert len(calls) == 1                  # a bug is not retried


def test_queue_rejects_when_full_dedupes_keys_and_survives_bad_jobs():
    async def scenario():
        gate = asyncio.Event()

        async def handler(p):
            await gate.wait()
            if p.get("boom"):
                raise ValueError("bad job")
            return {"ok": True}

        q = JobQueue(handler, workers=1, max_waiting=2)
        a = q.submit({"boom": True}, key="k1")
        assert q.submit({"boom": True}, key="k1") is a    # same key, same job
        await asyncio.sleep(0)                            # worker takes job a
        q.submit({}), q.submit({})
        with pytest.raises(QueueFull):
            q.submit({})
        gate.set()
        await q.drain()
        await q.close()
        return [j.status for j in q.jobs.values()]

    assert asyncio.run(scenario()) == ["failed", "done", "done"]


def test_every_good_draft_passes_and_every_bad_one_is_flagged():
    for t in GOOD:
        assert check_draft(t.format(o="48213"), "48213") == []
    assert check_draft(BAD[0].format(o="48213"), "48213") == ["mentions a refund"]
    assert check_draft(BAD[1], "48213") == ["does not name the order", "left a template placeholder"]


def test_properties_hold_over_many_nondeterministic_samples():
    """Never assert on exact words. Sample many times and assert on properties."""
    with llm.use(FlakyModel(seed=3, error_rate=0, hang_rate=0, latency=(0, 0))):
        results = [asyncio.run(draft_reply({"order_id": 48213, "message": "late"})) for _ in range(200)]
    texts = {r["draft"] for r in results}
    flagged = sum(r["needs_human"] for r in results)
    assert len(texts) == len(GOOD) + len(BAD)          # the outputs really do vary
    assert 0.05 < flagged / 200 < 0.2                  # bad drafts are caught, at about their rate
    assert all(r["problems"] == check_draft(r["draft"], "48213") for r in results)


def test_http_flow_accept_then_poll(monkeypatch):
    with llm.use(FlakyModel(seed=0, error_rate=0, hang_rate=0, bad_rate=0)):
        with TestClient(create_app(workers=2)) as c:
            r = c.post("/drafts", json={"order_id": 48213, "message": "late"},
                       headers={"Idempotency-Key": "abc"})
            assert r.status_code == 202
            job = r.json()["id"]
            assert c.post("/drafts", json={"order_id": 48213, "message": "late"},
                          headers={"Idempotency-Key": "abc"}).json()["id"] == job
            for _ in range(100):
                body = c.get(f"/drafts/{job}").json()
                if body["status"] == "done":
                    break
                time.sleep(0.01)
            assert body["status"] == "done" and "48213" in body["result"]["draft"]
            assert c.post("/drafts", json={"order_id": 0, "message": ""}).status_code == 422
            assert c.get("/drafts/nope").status_code == 404


def test_http_returns_429_with_retry_after_when_the_queue_is_full():
    with llm.use(FlakyModel(seed=0, error_rate=0, hang_rate=0, latency=(0.3, 0.3))):
        with TestClient(create_app(workers=1, max_waiting=1)) as c:
            codes = [c.post("/drafts", json={"order_id": 1 + i, "message": "x"}) for i in range(4)]
            assert [r.status_code for r in codes].count(429) >= 1
            busy = next(r for r in codes if r.status_code == 429)
            assert busy.headers["retry-after"] == "2"
