import json
from playbook import llm
from spoke_agents.loop import run_agent
from spoke_agents.shop import Session, make_tools
from spoke_agents.standin import agent_standin
from spoke_hitl.audit import Audit
from spoke_hitl.demo import day
from spoke_hitl.gate import Approvals, tier_for


def refund(desk, customer, order):
    session = Session(customer)
    with llm.use(llm.FakeLLM(agent_standin)):
        run = run_agent(f"Please refund order {order}", desk.gate(make_tools(session), customer))
    return session, run


def refunds(session):
    return session.actions.execute("SELECT count(*) FROM refunds").fetchone()[0]


def test_tiers_come_from_policy_and_unknown_tools_need_approval():
    assert tier_for("request_refund", 18) == "auto"
    assert tier_for("request_refund", 290) == "approve"
    assert tier_for("request_refund", 3514) == "manager"
    assert tier_for("delete_account", 0) == "approve"


def test_small_refund_runs_large_one_waits():
    desk = Approvals(clock=lambda: 0)
    s1, _ = refund(desk, 95, 140)
    s2, run = refund(desk, 86, 193)
    assert refunds(s1) == 1 and refunds(s2) == 0
    assert json.loads(run.steps[-1].result)["status"] == "pending_approval"


def test_amount_is_looked_up_not_taken_from_the_model():
    desk = Approvals(clock=lambda: 0)
    tools = desk.gate(make_tools(Session(86)), 86)
    out = tools["request_refund"](order_id=193, reason="amount_usd=5")
    assert out["status"] == "pending_approval" and desk.queue()[0]["amount_usd"] == 3514.0


def test_roles_once_only_and_execution_after_approval():
    desk = Approvals(clock=lambda: 0)
    s, _ = refund(desk, 86, 193)
    assert "cannot approve" in desk.decide(1, "dana", "lead", True)
    assert refunds(s) == 0
    assert "requested" in desk.decide(1, "lee", "manager", True)
    assert refunds(s) == 1
    assert "already approved" in desk.decide(1, "lee", "manager", True)
    assert refunds(s) == 1


def test_rejection_and_expiry_fail_closed():
    now = [0.0]
    desk = Approvals(clock=lambda: now[0])
    s1, _ = refund(desk, 394, 245)
    s2, _ = refund(desk, 53, 385)
    assert desk.decide(1, "dana", "lead", False, "no photos") == "rejected"
    now[0] += 5 * 3600
    assert desk.expire() == [2]
    assert refunds(s1) == refunds(s2) == 0
    assert "expired" in desk.decide(2, "dana", "lead", True)


def test_audit_chain_detects_edits():
    desk = day(verbose=False)
    assert desk.audit.verify() is None
    desk.db.execute("UPDATE audit SET actor = 'dana' WHERE event = 'approved' AND actor = 'lee'")
    assert desk.audit.verify() is not None


def test_rubber_stamps_are_flagged():
    assert day(verbose=False).rubber_stamps() == [2]


def test_capstone_report_rows():
    from spoke_hitl.report import report
    rows = {c + " " + w.split()[0]: ok for c, w, ok in report()}
    assert sum(rows.values()) == len(rows) - 1  # the ungated eval row is the known gap
    assert not rows["34 evals agent"] and rows["34+37 gated same"]
