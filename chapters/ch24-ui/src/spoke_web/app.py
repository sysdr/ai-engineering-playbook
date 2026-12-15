"""Spoke's web API: stream answers as server-sent events, link every vote to its trace."""

from __future__ import annotations
import asyncio
import json
import pathlib
import re
import sqlite3
import time
import uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from pydantic import BaseModel, Field
from playbook import llm
from spoke_embed.corpus import load_corpus
from spoke_rag.answer import SYSTEM
from spoke_rag.cli import build

STATIC = pathlib.Path(__file__).parent / "static"


class Ask(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class Feedback(BaseModel):
    trace_id: str
    rating: int = Field(ge=-1, le=1)  # -1 thumbs down, 1 thumbs up
    comment: str = ""
    correction: str = ""  # "the right answer is ..." is the most valuable field


def sse(event: str, data) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def create_app(db_path: str = "spoke-web.sqlite", retriever=None) -> FastAPI:
    app = FastAPI(title="Spoke")
    db = sqlite3.connect(db_path, check_same_thread=False)
    db.executescript("""
      CREATE TABLE IF NOT EXISTS traces(id TEXT PRIMARY KEY, question TEXT, sources TEXT, answer TEXT,
                                        ttft_ms REAL, total_ms REAL, stopped INTEGER, at REAL);
      CREATE TABLE IF NOT EXISTS feedback(trace_id TEXT REFERENCES traces(id), rating INTEGER, comment TEXT,
                                          correction TEXT, at REAL);""")
    docs = {d.id: d for d in load_corpus()}
    state = {"r": retriever}

    def r():
        if state["r"] is None:
            state["r"] = build("structure", "hybrid", "overlap")
        return state["r"]

    def sources_of(chunks) -> list[dict]:
        return [
            {
                "n": i,
                "doc_id": c.doc_id,
                "title": docs[c.doc_id].title,
                "heading": c.heading,
                "url": f"/help/{c.doc_id}#{_anchor(c.heading)}",
            }
            for i, c in enumerate(chunks, 1)
        ]

    def save_trace(*row) -> None:
        db.execute("INSERT INTO traces VALUES (?,?,?,?,?,?,?,?)", row)
        db.commit()

    # --8<-- [start:stream]
    @app.post("/api/ask")
    async def ask(body: Ask, request: Request):
        trace_id, t0 = uuid.uuid4().hex[:16], time.perf_counter()
        chunks, _ = r().retrieve(body.question, ["public"])  # public docs only

        async def events():
            yield sse("meta", {"trace_id": trace_id})  # (1) id first
            sources = sources_of(chunks)
            yield sse("sources", sources)  # (2) sources before the answer
            src = "\n".join(
                f'<source n="{s["n"]}" doc="{s["doc_id"]}">\n{c.text}\n</source>'
                for s, c in zip(sources, chunks)
            )
            prompt = f"{src}\n\nQuestion: {body.question}"
            parts, ttft, stopped = [], None, False
            for delta in llm.stream("fast", SYSTEM, prompt, max_tokens=400):
                if await request.is_disconnected():  # (3) Stop: stop paying
                    stopped = True
                    break
                ttft = ttft or (time.perf_counter() - t0) * 1000
                parts.append(delta)
                yield sse("token", delta)
                await asyncio.sleep(0)
            total = (time.perf_counter() - t0) * 1000
            answer, now = "".join(parts), time.time()
            save_trace(trace_id, body.question, json.dumps(sources), answer,
                       ttft, total, int(stopped), now)  # fmt: skip
            yield sse("done", {"ttft_ms": ttft, "total_ms": total})

        no_buffering = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
        return StreamingResponse(  # (4)
            events(), media_type="text/event-stream", headers=no_buffering
        )

    # --8<-- [end:stream]

    @app.post("/api/feedback")
    def feedback(f: Feedback):
        known = "SELECT 1 FROM traces WHERE id = ?"
        if not db.execute(known, (f.trace_id,)).fetchone():
            raise HTTPException(404, "unknown trace")  # noise without a trace
        db.execute(
            "INSERT INTO feedback VALUES (?,?,?,?,?)",
            (f.trace_id, f.rating, f.comment, f.correction, time.time()),
        )
        db.commit()
        return {"ok": True}

    @app.get("/help/{doc_id}", response_class=HTMLResponse)
    def help_page(doc_id: str):
        d = docs.get(doc_id)
        if not d or d.audience != "public":
            raise HTTPException(404)
        body = "".join(
            f'<h2 id="{_anchor(l.lstrip("# "))}">{l.lstrip("# ")}</h2>'
            if l.startswith("#")
            else f"<p>{l}</p>"
            for l in d.text.splitlines()
            if l.strip()
        )
        return f"<!doctype html><title>{d.title}</title><main>{body}</main>"

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    app.state.db = db
    return app


def _anchor(heading: str) -> str:
    return "".join(ch if ch.isalnum() else "-" for ch in heading.lower()).strip(
        "-"
    )


def stand_in(msgs) -> str:
    """Offline demo model: quotes the first plain sentence of source 1."""
    m = re.search(
        r'<source n="1"[^>]*>\n(.*?)</source>', msgs[-1]["content"], re.S
    )
    lines = [l for l in (m.group(1) if m else "").splitlines()]
    plain = [l for l in lines if l and not l.startswith(("#", "|", "-"))]
    return (
        (plain[0].split(". ")[0].rstrip(".") + ". [1]") if plain else "NO_ANSWER"
    )


def main(argv=None):
    import argparse
    import uvicorn

    ap = argparse.ArgumentParser(prog="spoke-web")
    ap.add_argument("--demo", action="store_true", help="offline stand-in model")
    ap.add_argument("--port", type=int, default=8024)
    a = ap.parse_args(argv)
    app = create_app()
    if not a.demo:
        return uvicorn.run(app, host="127.0.0.1", port=a.port)
    with llm.use(llm.FakeLLM(stand_in)):
        uvicorn.run(app, host="127.0.0.1", port=a.port)
