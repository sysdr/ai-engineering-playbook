"""A bounded job queue with a fixed number of workers.

Requests are accepted only while there is room, so a traffic spike becomes fast
"try again" answers instead of a pile of requests that all time out together."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field


class QueueFull(RuntimeError):
    pass


@dataclass
class Job:
    id: str
    payload: dict
    status: str = "queued"          # queued -> running -> done | failed
    result: dict | None = None
    error: str | None = None


# --8<-- [start:queue]
@dataclass
class JobQueue:
    handler: Callable[[dict], Awaitable[dict]]
    workers: int = 4
    max_waiting: int = 20
    jobs: dict[str, Job] = field(default_factory=dict)
    by_key: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        self.queue: asyncio.Queue[Job] = asyncio.Queue(self.max_waiting)
        self.tasks = [asyncio.create_task(self._work()) for _ in range(self.workers)]

    def submit(self, payload: dict, key: str | None = None) -> Job:
        if key and key in self.by_key:                    # (1) same key, same job: safe to resend
            return self.jobs[self.by_key[key]]
        job = Job(uuid.uuid4().hex[:12], payload)
        try:
            self.queue.put_nowait(job)                    # (2) never wait for room
        except asyncio.QueueFull:
            raise QueueFull("busy, retry shortly") from None
        self.jobs[job.id] = job
        if key:
            self.by_key[key] = job.id
        return job

    async def _work(self):
        while True:
            job = await self.queue.get()
            job.status = "running"
            try:
                job.result, job.status = await self.handler(job.payload), "done"
            except Exception as e:                        # (3) one bad job never kills a worker
                job.error, job.status = str(e), "failed"
            finally:
                self.queue.task_done()
# --8<-- [end:queue]

    async def drain(self):
        await self.queue.join()

    async def close(self):
        for t in self.tasks:
            t.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)
