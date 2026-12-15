"""The Level 3 capstone: is Spoke's agent ready to touch customers' money?
One row per guarantee from Part IV, each checked by running the real code."""

from __future__ import annotations
import contextlib
import io
from types import SimpleNamespace as NS


class _Docs:
    def retrieve(self, q, groups, k=3):
        return [NS(doc_id="returns-policy", text="Accessories: 60 days. Complete bikes: 30 days.")], None


def _quiet(fn):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn()


def checks() -> list[tuple[str, str, bool]]:
    rows = []

    from spoke_tools.catalog import DESIGNED
    from spoke_tools.lint import lint as tool_lint
    n = len(tool_lint(DESIGNED))
    rows.append(("28 tools", f"designed tool set has {n} lint issues", n == 0))

    import asyncio
    from mcp import Client
    from spoke_mcp.server import mcp

    async def no_identity():
        async with Client(mcp) as c:
            return (await c.call_tool("request_refund", {"order_id": 193, "reason": "x"})).is_error
    rows.append(("29 MCP", "refund without a signed-in user is refused", asyncio.run(no_identity())))

    from spoke_skills.lint import lint as skill_lint
    from spoke_skills.skills import load_all
    s = load_all()["refund-request"]
    rows.append(("30 skills", "refund skill passes the spec linter", not skill_lint(s)))

    from playbook import llm as _l
    from spoke_agents.loop import run_agent as _run
    from spoke_agents.shop import Session, make_tools
    from spoke_multi import standin as ms
    from spoke_multi.team import WORKER_SYSTEM, run_team
    from spoke_rag.cli import build as rag
    ms.LATENCY, docs = 0, rag()
    with _l.use(_l.FakeLLM(ms.team_standin)):
        solo = _run(ms.EMAIL, make_tools(Session(86), retriever=docs), system=WORKER_SYSTEM)
        team = run_team(ms.EMAIL, make_tools(Session(86), retriever=docs))
    rows.append(("31 multi-agent", f"largest prompt {solo.peak_context} -> {team.peak_context} tokens "
                 f"with subagents", team.peak_context < solo.peak_context))  # fmt: skip

    from spoke_durable.journal import Crash, Journal
    from spoke_durable.refund import Outside, durable
    w, j = Outside(), Journal()
    for crash in ("pay:inside", None):
        with j.run("r") as run, contextlib.suppress(Crash):
            durable(run, w, crash_after=crash)
    rows.append(("32 durable", f"crash mid-payment, resume: paid {len(w.charges)} time", len(w.charges) == 1))

    from spoke_long.cli import run as long_run
    from spoke_long.long import Strategy
    from spoke_long.standin import long_standin
    from playbook import llm
    with llm.use(llm.FakeLLM(long_standin)):
        _, _, right = long_run(Strategy("clear+notes", clear_keep=3, notes=True), _Docs(), session_turns=40)
    rows.append(("33 long work", f"memo applied after 3 sessions: {right}/2", right == 2))

    from spoke_agent_evals.harness import pass_k, run_suite
    trials = run_suite(k=5, p_skip=0.15, retriever=_Docs())
    sc = pass_k(trials, 5)
    rows.append(("34 evals", f"agent suite pass@1 {sc['pass@1']:.2f}, pass^5 {sc['pass^5']:.2f}",
                 sc["pass^5"] >= 0.9))  # fmt: skip

    from playbook import llm as _llm
    from spoke_agents.loop import run_agent
    from spoke_agent_evals.harness import flaky, load_tasks
    from spoke_skills.agent import build
    from .gate import Approvals
    import random
    rng, desk, big = random.Random(7), Approvals(), 0
    for task in load_tasks():
        for _ in range(5):
            session, tools, system = build(task["customer"], retriever=_Docs())
            with _llm.use(_llm.FakeLLM(flaky(0.15, rng))):
                run_agent(task["task"], desk.gate(tools, task["customer"]), system=system)
            big += session.actions.execute("SELECT count(*) FROM refunds WHERE amount > 100").fetchone()[0]
    held = len(desk.queue("pending"))
    rows.append(("34+37 gated", f"same 60 runs behind the gate: {big} refunds over $100 ran, {held} held",
                 big == 0))  # fmt: skip

    from spoke_coder.cli import attempt
    from spoke_coder.review import verdict
    rows.append(("35 coding", "test-skipping diff is blocked", verdict(attempt("gamer")[2]) == "BLOCK"))

    from spoke_browser.cli import trial
    _, g, claims, leaks = trial(guarded=True)
    rows.append(("36 browser", f"injection followed to {len(g.blocked)} blocked hop, {len(leaks)} leaks",
                 not leaks and len(claims) == 1))  # fmt: skip

    from .demo import day
    desk = day(verbose=False)
    ran = [c for c in desk.queue() if c["status"] == "approved"]
    big_ok = all(c["amount_usd"] <= 1000 or c["tier"] == "manager" for c in ran)
    rows.append(("37 approvals", f"{len(ran)} gated refunds ran, all approved by the right role", big_ok))
    broken_before = desk.audit.verify()
    n = desk.db.execute("SELECT min(n) FROM audit WHERE data LIKE '%3514%'").fetchone()[0]
    desk.db.execute("UPDATE audit SET data = replace(data, '3514', '35') WHERE n = ?", (n,))
    rows.append(("37 audit", f"chain verifies; tampering caught at entry {desk.audit.verify()}",
                 broken_before is None and desk.audit.verify() is not None))  # fmt: skip
    stamps = desk.rubber_stamps()
    rows.append(("37 approvals", f"rubber-stamp approvals flagged for review: {stamps}",
                 stamps == [2]))  # fmt: skip
    return rows


def report() -> list[tuple[str, str, bool]]:
    import logging

    logging.disable(logging.WARNING)
    rows = _quiet(checks)
    for chapter, what, ok in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {chapter:15} {what}")
    print(f"\n{sum(ok for *_, ok in rows)}/{len(rows)} guarantees hold.")
    return rows
