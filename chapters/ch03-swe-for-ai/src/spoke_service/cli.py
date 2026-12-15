"""spoke-service: run the HTTP service, or a load demo against the flaky offline model."""

from __future__ import annotations

import argparse
import asyncio
import statistics
import time

from playbook import llm

from .drafts import draft_reply
from .flaky import FlakyModel
from .jobs import JobQueue, QueueFull


async def load(n: int, workers: int, max_waiting: int, safe: bool, burst: int) -> dict:
    opts = {"timeout": 0.5, "attempts": 3, "base_delay": 0.05} if safe else \
           {"timeout": 60.0, "attempts": 1, "base_delay": 0.0}
    done_at: dict[str, float] = {}

    async def handler(p):
        t0 = time.perf_counter()
        try:
            return await draft_reply(p, **opts)
        finally:
            done_at[p["k"]] = time.perf_counter() - t0

    q = JobQueue(handler, workers, max_waiting if safe else 10_000)
    rejected, jobs = 0, []
    for i in range(n):
        try:
            jobs.append(q.submit({"order_id": 48000 + i, "message": "Where is my order?", "k": i}))
        except QueueFull:
            rejected += 1
        if (i + 1) % burst == 0:
            await asyncio.sleep(0.15)
    await q.drain()
    await q.close()
    lat = sorted(done_at.values())
    return {"accepted": len(jobs), "rejected": rejected,
            "done": sum(j.status == "done" for j in jobs),
            "failed": sum(j.status == "failed" for j in jobs),
            "flagged": sum(bool(j.result and j.result["needs_human"]) for j in jobs),
            "p50": statistics.median(lat), "p95": lat[int(0.95 * (len(lat) - 1))]}


def cmd_demo(a):
    print(f"{a.n} requests in bursts of {a.burst}; model: 10% overload errors, 3% hangs of 2 s, "
          "10% bad drafts")
    print(f"{'service':10s} {'accepted':>8s} {'429':>5s} {'done':>5s} {'failed':>6s} "
          f"{'flagged':>7s} {'p50 s':>6s} {'p95 s':>6s}")
    for safe in (False, True):
        with llm.use(FlakyModel(seed=a.seed)):
            r = asyncio.run(load(a.n, a.workers, a.max_waiting, safe, a.burst))
        print(f"{'safe' if safe else 'naive':10s} {r['accepted']:>8d} {r['rejected']:>5d} "
              f"{r['done']:>5d} {r['failed']:>6d} {r['flagged']:>7d} {r['p50']:>6.2f} {r['p95']:>6.2f}")


def cmd_serve(a):
    import uvicorn

    from .app import create_app
    if a.offline:
        llm._backend = FlakyModel(seed=a.seed)   # demo only: every request hits the flaky model
    uvicorn.run(create_app(), host="127.0.0.1", port=a.port)


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-service")
    sub = p.add_subparsers(required=True)
    d = sub.add_parser("demo", help="naive versus safe, against the flaky offline model")
    d.add_argument("--n", type=int, default=120)
    d.add_argument("--burst", type=int, default=15)
    d.add_argument("--workers", type=int, default=8)
    d.add_argument("--max-waiting", type=int, default=24)
    d.add_argument("--seed", type=int, default=1)
    d.set_defaults(fn=cmd_demo)
    s = sub.add_parser("serve", help="run the HTTP service")
    s.add_argument("--port", type=int, default=8003)
    s.add_argument("--offline", action="store_true")
    s.add_argument("--seed", type=int, default=1)
    s.set_defaults(fn=cmd_serve)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
