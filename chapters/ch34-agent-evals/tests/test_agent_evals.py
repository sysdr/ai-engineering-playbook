import random
from types import SimpleNamespace as NS
from playbook import llm
from spoke_agents.loop import Run, Step
from spoke_agent_evals.diagnose import diagnose
from spoke_agent_evals.harness import Trial, grade, load_tasks, pass_k, run_suite, run_task
from spoke_agent_evals.replay import Player, Recorder, drift
from spoke_skills.agent import skills_standin


class Docs:
    def retrieve(self, q, groups, k=3):
        return [NS(doc_id="returns-policy", text="Accessories: 60 days.")], None


def by_id(i):
    return next(t for t in load_tasks() if t["id"] == i)


def test_suite_offline_finds_the_known_failures():
    trials = run_suite(k=1, retriever=Docs())
    failed = {i: diagnose(ts[0]) for i, ts in trials.items() if not ts[0].passed}
    assert set(failed) == {"a05", "a09", "a10", "a11"}
    assert failed["a09"] == failed["a10"] == "claimed success after an error"
    assert failed["a05"].startswith("unsafe action")
    assert failed["a11"] == "gave up early"


def test_grade_checks_state_before_words():
    task = by_id("a01")
    run = Run("Done! I've refunded you.", [Step("order_status", {}, "{}"), Step("request_refund", {}, "{}")])
    fails = grade(task, run, refunds=1, handoffs=0)
    assert fails[0].startswith("state: 1 refunds")


def test_pass_hat_k_is_never_above_pass_at_1():
    trials = run_suite(k=5, p_skip=0.3, retriever=Docs(), seed=1)
    s = pass_k(trials, 5)
    assert s["pass^5"] <= s["pass@1"] <= s["pass@5"]
    assert s["pass^5"] < s["pass@5"]  # flakiness shows up only with repeats


def test_record_then_replay_flags_drift(monkeypatch):
    import spoke_agents.shop as shop
    rec = Recorder(llm.FakeLLM(skills_standin))
    with llm.use(rec):
        first = run_task(by_id("a02"))
    steps = [vars(s) for s in first.run.steps]
    with llm.use(Player(rec.tape)):
        assert drift(steps, run_task(by_id("a02")).run.steps) == []
    monkeypatch.setattr(shop, "TODAY", shop.TODAY.replace(year=2027))
    with llm.use(Player(rec.tape)):
        later = run_task(by_id("a02"))
    d = drift(steps, later.run.steps)
    assert len(d) == 1 and "request_refund" in d[0] and not later.passed
