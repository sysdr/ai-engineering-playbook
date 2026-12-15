"""Spoke as a service. One process, three endpoints that matter:

/healthz  is the process alive? The orchestrator restarts it if not.
/readyz   should it get traffic? The load balancer skips it if not.
/chat     the work."""

from __future__ import annotations
import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Response
from pydantic import BaseModel
from playbook import llm
from spoke_guards.pii import redact
from spoke_ops.registry import load
from spoke_reliability.client import DEGRADED, Breaker


class Ask(BaseModel):
    message: str
    channel: str = "web"


def create_app(prompt: str = "support", version: str | None = None) -> FastAPI:
    version = version or os.environ.get("SPOKE_PROMPT_VERSION", "v5")
    state = {"prompt": None, "draining": False, "breaker": Breaker(), "in_flight": 0}

    @asynccontextmanager
    async def lifespan(app):
        state["prompt"] = load(prompt, version)  # fail at start, not on the first customer
        yield
        state["draining"] = True  # SIGTERM: stop taking new work, finish what's running

    app = FastAPI(lifespan=lifespan)
    app.state.spoke = state

    # --8<-- [start:health]
    @app.get("/healthz")
    def healthz():
        return {"ok": True}  # (1) never checks the provider

    @app.get("/readyz")
    def readyz(response: Response):
        local_ok = state["prompt"] is not None and not state["draining"]  # (2)
        provider = "open" if not state["breaker"].allow(time.monotonic()) else "closed"
        if not local_ok:
            response.status_code = 503
        return {"ready": local_ok, "prompt": state["prompt"] and state["prompt"]["digest"],
                "breaker": provider}  # (3) reported, not used to fail  # fmt: skip
    # --8<-- [end:health]

    @app.post("/chat")
    def chat(ask: Ask):
        p, b, now = state["prompt"], state["breaker"], time.monotonic()
        if not b.allow(now):
            return {"answer": DEGRADED.format(t="T-auto"), "degraded": True}
        state["in_flight"] += 1
        try:
            reply = llm.complete(p.get("model", "fast"), p["body"], redact(ask.message))
            b.record(now, True)
            return {"answer": reply.text, "prompt": p["digest"], "degraded": False}
        except Exception:
            b.record(now, False)
            return {"answer": DEGRADED.format(t="T-auto"), "degraded": True}
        finally:
            state["in_flight"] -= 1

    return app


app = create_app()
