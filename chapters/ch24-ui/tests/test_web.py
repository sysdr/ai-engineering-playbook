import json
import re
import time
from fastapi.testclient import TestClient
from playbook import llm
from spoke_rag.cli import build
from spoke_web.app import STATIC, create_app

R = build("structure", "hybrid", "overlap")


def events(text):
    return [(re.search(r"^event: (.*)$", b, re.M).group(1), json.loads(re.search(r"^data: (.*)$", b, re.M).group(1)))
            for b in text.strip().split("\n\n")]


def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "w.sqlite"), retriever=R))


def test_stream_order_and_first_token_time(tmp_path):
    c = client(tmp_path)
    with llm.use(llm.FakeLLM(lambda m: "Bikes have a 30-day return window [1].")):
        t0 = time.perf_counter()
        res = c.post("/api/ask", json={"question": "how long to return a bike"})
    ev = events(res.text)
    kinds = [k for k, _ in ev]
    assert kinds[0] == "meta" and kinds[1] == "sources" and kinds[-1] == "done" and "token" in kinds
    assert ev[-1][1]["ttft_ms"] < 1000
    assert all(s["url"].startswith("/help/") for s in ev[1][1])


def test_feedback_is_linked_to_its_trace(tmp_path):
    c = client(tmp_path)
    with llm.use(llm.FakeLLM(lambda m: "NO_ANSWER")):
        trace = events(c.post("/api/ask", json={"question": "do you sell scooters"}).text)[0][1]["trace_id"]
    assert c.post("/api/feedback", json={"trace_id": trace, "rating": -1, "correction": "We don't."}).status_code == 200
    assert c.post("/api/feedback", json={"trace_id": "nope", "rating": 1}).status_code == 404
    row = c.app.state.db.execute("SELECT t.question, f.correction FROM feedback f JOIN traces t ON t.id = f.trace_id").fetchone()
    assert row == ("do you sell scooters", "We don't.")


def test_citation_links_open_the_right_section(tmp_path):
    c = client(tmp_path)
    page = c.get("/help/returns-policy#how-refunds-are-paid").text
    assert 'id="how-refunds-are-paid"' in page
    assert c.get("/help/staff-fraud-review").status_code == 404     # staff notes never served


def test_page_basics_for_accessibility_and_states():
    html = (STATIC / "index.html").read_text()
    assert 'aria-live="polite"' in html and 'role="status"' in html and '<label for="q"' in html
    for state in ("Searching the help center", "Stopped.", "Something went wrong", "couldn't find this"):
        assert state in html
    assert all('aria-label=' in b for b in re.findall(r"<button[^>]*>[^A-Za-z<]*</button>", html))


def test_rejects_empty_question(tmp_path):
    assert client(tmp_path).post("/api/ask", json={"question": ""}).status_code == 422
