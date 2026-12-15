import pytest
from playbook import llm
from spoke_agents.shop import Session, make_tools
from spoke_agents.standin import agent_standin
from spoke_durable.agent import durable_agent
from spoke_durable.journal import Crash, Journal
from spoke_durable.refund import ORDER, Outside, durable, naive


def attempt(fn, *a, **k):
    try:
        return fn(*a, **k)
    except Crash:
        return None


def test_naive_retry_pays_twice():
    w = Outside()
    attempt(naive, w, crash_after="pay")
    naive(w)
    assert len(w.charges) == 2


@pytest.mark.parametrize("crash", ["pay", "pay:inside"])
def test_journal_resumes_without_paying_twice(crash, tmp_path):
    w, j = Outside(), Journal(str(tmp_path / "j.db"))
    with j.run("r1") as run:
        attempt(durable, run, w, crash_after=crash)
    j2 = Journal(str(tmp_path / "j.db"))  # a new process reads the same file
    with j2.run("r1") as run:
        assert durable(run, w) == "pay-0"
    assert w.charges == [ORDER["total"]] and len(w.emails) == 1


def test_changed_code_under_a_running_workflow_is_caught():
    j = Journal()
    with j.run("r1") as run:
        run.step("lookup", lambda: 1)
    with j.run("r1") as run, pytest.raises(RuntimeError, match="was 'lookup'"):
        run.step("pay", lambda: 2)


def test_durable_agent_resume_skips_paid_model_calls():
    session = Session(95)
    tools = make_tools(session)
    fake, j = llm.FakeLLM(agent_standin), Journal()
    with llm.use(fake):
        with j.run("t") as run:
            attempt(durable_agent, run, "Please refund order 140", tools, crash_at_turn=2)
        first = len(fake.calls)
        with j.run("t") as run:
            answer = durable_agent(run, "Please refund order 140", tools)
    assert first == 2 and len(fake.calls) - first == 1
    assert session.actions.execute("SELECT count(*) FROM refunds").fetchone()[0] == 1
    assert "140" in answer


def test_langgraph_checkpointer_resumes_and_interrupts():
    pytest.importorskip("langgraph")
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command
    from spoke_durable.lg import build

    w = Outside()
    wf = build(w, InMemorySaver(), ["pay"])
    cfg = {"configurable": {"thread_id": "r1"}}
    attempt(wf.invoke, 140, cfg)
    assert wf.invoke(None, cfg) == "pay-0" and w.attempts == 1 and len(w.emails) == 1

    big = dict(ORDER, total=3514.0)
    w2 = Outside()
    wf2 = build(w2, InMemorySaver(), [], order=big)
    cfg2 = {"configurable": {"thread_id": "r2"}}
    wf2.invoke(193, cfg2)  # pauses at interrupt()
    assert w2.charges == []
    assert wf2.invoke(Command(resume=True), cfg2) == "pay-0" and w2.charges == [3514.0]
