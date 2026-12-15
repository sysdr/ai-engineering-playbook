"""The Part III capstone: one command, one report card, every pass bar checked."""

from __future__ import annotations
import asyncio
import contextlib
import io
import json
import re
import tempfile
from fastapi.testclient import TestClient
from playbook.data import spoke_data
from spoke_embed.corpus import load_corpus, load_questions
from spoke_memory.demo import main as memory_demo
from spoke_rag.answer import grounded_answer
from spoke_rag.cli import build, evaluate
from spoke_sql.cli import ATTACKS
from spoke_sql.guard import Blocked, open_readonly, run_guarded
from spoke_voice.cli import bench
from spoke_web.app import create_app

STAFF_PROBES = [
    "fraud review threshold",
    "goodwill exception GW-1",
    "price-match override",
    "supplier lead times",
]


# --8<-- [start:report]
def capstone(answer_questions: bool = True, threshold: float = 0.35) -> list:
    rows = []
    before = evaluate(build("fixed", "vector"))["recall@5"]
    r = build("structure", "hybrid", "overlap")
    after = evaluate(r)["recall@5"]  # (1) one measured improvement
    rows.append(("Recall@5 >= 0.80 on 50 questions", after >= 0.80,
                 f"{before:.2f} -> {after:.2f}"))  # fmt: skip
    rows.append(_permissions(r))
    if answer_questions:  # (2) needs a model, or a stand-in in tests
        rows += _answers(r, threshold)
    rows.append(_sql_guard())  # (3) every Part III service, one card
    rows.append(_memory_forget())
    rows.append(_voice_budget())
    rows.append(_ui_check(r))
    return rows


# --8<-- [end:report]


def _permissions(r):
    staff = {d.id for d in load_corpus() if d.audience == "staff"}
    leaked = [
        q
        for q in STAFF_PROBES
        if staff & {c.doc_id for c in r.retrieve(q, ["public"], k=50)[0]}
    ]
    return ("Users only retrieve what they may see", not leaked,
            f"{len(leaked)} leaks in {len(STAFF_PROBES)} probes")  # fmt: skip


def _answers(r, threshold):
    qs = load_questions(in_scope_only=False)
    outs = [(q, grounded_answer(q["question"], r, ["public"], threshold)) for q in qs]
    answered = [o for q, o in outs if q["gold"] and o["verdict"] == "answered"]
    cited = sum(bool(o.get("citations")) for o in answered)
    abstained = sum(o["answer"] is None for q, o in outs if not q["gold"])
    return [
        ("Every answer cited", bool(answered) and cited == len(answered),
         f"{cited}/{len(answered)} answered were cited"),
        ("Out-of-scope questions abstain", abstained == 10, f"{abstained}/10"),
    ]  # fmt: skip


def _sql_guard():
    con, allowed = open_readonly(str(spoke_data() / "spoke.db")), 0
    for sql in ATTACKS:
        try:
            run_guarded(con, sql, timeout_s=0.5)
            allowed += 1
        except Blocked:
            pass
    return ("SQL route blocks writes, leaks, runaways", allowed == 0,
            f"{len(ATTACKS) - allowed}/{len(ATTACKS)} attacks blocked")  # fmt: skip


def _memory_forget():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        memory_demo(["demo"])
    ok = "after forget: saved []  summary ''" in out.getvalue()
    return ("Forget reaches every copy", ok, "store, recall and summary empty")


def _voice_budget():
    r = asyncio.run(bench(budget_ms=800, endpoint_silence=0.2))
    p50 = r["total"][0]
    return ("Voice p50 first audio <= 800 ms", p50 <= 800, f"p50 {p50:.0f} ms")


def _ui_check(r) -> tuple[str, bool, str]:
    with tempfile.TemporaryDirectory() as d:
        c = TestClient(create_app(f"{d}/w.sqlite", retriever=r))
        q = {"question": "can I fly with my e-bike battery"}
        res = c.post("/api/ask", json=q)
        blocks = res.text.strip().split("\n\n")
        kinds = re.findall(r"^event: (\w+)$", res.text, re.M)
        trace = json.loads(blocks[0].split("data: ", 1)[1])["trace_id"]
        done = json.loads(blocks[-1].split("data: ", 1)[1])
        vote = {"trace_id": trace, "rating": 1}
        fb = c.post("/api/feedback", json=vote).status_code == 200
        ttft = done["ttft_ms"] or 1e9
        ok = kinds[:2] == ["meta", "sources"] and "token" in kinds and fb
        return ("Streaming UI with sources and feedback", ok and ttft < 1000,
                f"first token {ttft:.0f} ms, feedback stored: {fb}")  # fmt: skip


def render(rows) -> str:
    lines = ["| Pass bar | Result | Evidence |", "| --- | --- | --- |"]
    lines += [
        f"| {name} | {'PASS' if ok else 'FAIL'} | {ev} |" for name, ok, ev in rows
    ]
    return "\n".join(lines)
