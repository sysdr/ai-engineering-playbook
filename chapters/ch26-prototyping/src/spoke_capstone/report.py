"""The Part III capstone: one command, one report card, every pass bar checked."""
from __future__ import annotations
import json
import re
import tempfile
import time
from fastapi.testclient import TestClient
from playbook import llm
from spoke_embed.corpus import load_corpus, load_questions
from spoke_rag.answer import grounded_answer
from spoke_rag.cli import build, evaluate
from spoke_web.app import create_app

STAFF_PROBES = ["fraud review threshold", "goodwill exception GW-1", "price-match override", "supplier lead times"]


# --8<-- [start:report]
def capstone(answer_questions: bool = True, threshold: float = 0.35) -> list[tuple[str, bool, str]]:
    rows = []
    before = evaluate(build("fixed", "vector"))["recall@5"]              # (1) one measured improvement
    r = build("structure", "hybrid", "overlap")
    after = evaluate(r)["recall@5"]
    rows.append(("Recall@5 >= 0.80 on 50 questions", after >= 0.80, f"{before:.2f} -> {after:.2f}"))
    staff = {d.id for d in load_corpus() if d.audience == "staff"}
    leaked = [q for q in STAFF_PROBES if staff & {c.doc_id for c in r.retrieve(q, ["public"], k=50)[0]}]
    rows.append(("Users only retrieve what they may see", not leaked, f"{len(leaked)} leaks"))
    if answer_questions:                                                 # (2) needs a model key
        qs = load_questions(in_scope_only=False)
        outs = [(q, grounded_answer(q["question"], r, ["public"], threshold)) for q in qs]
        cited = sum(bool(o.get("citations")) for q, o in outs if q["gold"] and o["verdict"] == "answered")
        answered = sum(o["verdict"] == "answered" for q, o in outs if q["gold"])
        abstained = sum(o["answer"] is None for q, o in outs if not q["gold"])
        rows.append(("Every answer cited", answered > 0 and cited == answered, f"{cited}/{answered} answered were cited"))
        rows.append(("Out-of-scope questions abstain", abstained == 10, f"{abstained}/10"))
    rows.append(_ui_check(r))                                            # (3) the UI, end to end
    return rows
# --8<-- [end:report]


def _ui_check(r) -> tuple[str, bool, str]:
    with tempfile.TemporaryDirectory() as d:
        c = TestClient(create_app(f"{d}/w.sqlite", retriever=r))
        res = c.post("/api/ask", json={"question": "how long do I have to return a bike"})
        kinds = re.findall(r"^event: (\w+)$", res.text, re.M)
        done = json.loads(res.text.strip().split("\n\n")[-1].split("data: ", 1)[1])
        trace = json.loads(res.text.split("\n\n")[0].split("data: ", 1)[1])["trace_id"]
        fb = c.post("/api/feedback", json={"trace_id": trace, "rating": 1}).status_code == 200
        ok = kinds[:2] == ["meta", "sources"] and "token" in kinds and fb and (done["ttft_ms"] or 1e9) < 1000
        return ("Streaming UI with sources and feedback", ok, f"first token {done['ttft_ms']:.0f} ms, feedback stored: {fb}")


def render(rows) -> str:
    lines = ["| Pass bar | Result | Evidence |", "| --- | --- | --- |"]
    lines += [f"| {name} | {'PASS' if ok else 'FAIL'} | {ev} |" for name, ok, ev in rows]
    return "\n".join(lines)
