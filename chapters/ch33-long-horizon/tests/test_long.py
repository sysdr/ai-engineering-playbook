from types import SimpleNamespace as NS
import pytest
from playbook import llm
from spoke_long import long as L
from spoke_long.cli import run
from spoke_long.desk import MEMO, backlog
from spoke_long.long import Strategy, clear_old_results
from spoke_long.standin import long_standin


class Docs:
    def retrieve(self, q, groups, k=3):
        doc = "returns-policy" if "return" in q or "send back" in q else "faq"
        return [NS(doc_id=doc, text=("Complete bikes: 30 days. " if doc == "returns-policy" else "") + "x " * 290)] * 3, None


@pytest.fixture(autouse=True)
def fake():
    with llm.use(llm.FakeLLM(long_standin)):
        yield


def test_backlog_puts_the_memo_early_and_return_questions_last():
    items = backlog()
    assert len(items) == 30 and items[1][1] == MEMO
    assert "send back" in items[-2][1] and "return" in items[-1][1]


def test_clearing_keeps_calls_but_drops_old_outputs():
    msgs = [{"role": "tool", "content": str(i), "tool_call_id": str(i)} for i in range(5)]
    clear_old_results(msgs, keep=2)
    assert [m["content"] for m in msgs] == ["[cleared]"] * 3 + ["3", "4"]


def test_no_management_overflows():
    desk, sessions, right = run(Strategy("none"), Docs())
    assert sessions[-1].stopped == "context_overflow" and len(desk.replies) < 30


def test_clearing_finishes_but_forgets_the_memo():
    desk, sessions, right = run(Strategy("clear", clear_keep=3), Docs())
    assert len(desk.replies) == 30 and right == 0


def test_compaction_keeps_the_memo_only_if_the_prompt_asks(monkeypatch):
    desk, _, right = run(Strategy("compact", compact_at=0.7), Docs())
    assert len(desk.replies) == 30 and right == 2
    monkeypatch.setattr(L, "COMPACT", "Summarize the work so far briefly.")
    desk, _, right = run(Strategy("compact", compact_at=0.7), Docs())
    assert right == 0


def test_notes_survive_new_sessions():
    desk, sessions, right = run(Strategy("clear+notes", clear_keep=3, notes=True), Docs(), session_turns=40)
    assert len(sessions) > 1 and len(desk.replies) == 30 and right == 2
    assert "45 days" in desk.read_notes()
    _, _, right = run(Strategy("compact", compact_at=0.7), Docs(), session_turns=40)
    assert right == 0  # a summary dies with its session
