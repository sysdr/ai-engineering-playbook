"""HTTP front for the drafting service: accept fast, work in the background, report honestly."""

from __future__ import annotations

from contextlib import asynccontextmanager
from functools import partial

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .drafts import draft_reply
from .jobs import JobQueue, QueueFull


class DraftRequest(BaseModel):
    order_id: int = Field(gt=0)
    message: str = Field(min_length=1, max_length=4000)


# --8<-- [start:app]
def create_app(workers: int = 4, max_waiting: int = 20, **call_opts) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.q = JobQueue(partial(draft_reply, **call_opts), workers, max_waiting)
        yield
        await app.state.q.close()

    app = FastAPI(title="Spoke drafts", lifespan=lifespan)

    @app.post("/drafts", status_code=202)                  # (1) accepted, not finished
    async def submit(req: DraftRequest, idempotency_key: str | None = Header(None)):
        try:
            job = app.state.q.submit(req.model_dump(), idempotency_key)
        except QueueFull:
            raise HTTPException(429, "busy, retry shortly",
                                headers={"Retry-After": "2"}) from None  # (2)
        return {"id": job.id, "status": job.status}

    @app.get("/drafts/{job_id}")
    async def status(job_id: str):
        job = app.state.q.jobs.get(job_id)
        if job is None:
            raise HTTPException(404, "no such job")
        return {"id": job.id, "status": job.status, "result": job.result,
                "error": job.error}

    @app.get("/health")
    async def health():
        return {"ok": True, "waiting": app.state.q.queue.qsize()}

    return app
# --8<-- [end:app]
