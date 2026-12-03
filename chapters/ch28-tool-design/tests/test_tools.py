from playbook.llm import Reply, ToolCall
from playbook import llm
from spoke_tools.catalog import DESIGNED, SAME_JOB, SPRAWL
from spoke_tools.lint import lint
from spoke_tools.select import footprint, load_requests, score


def test_designed_set_is_clean_and_sprawl_is_not():
    assert lint(DESIGNED) == []
    issues = lint(SPRAWL)
    assert any("ambiguous" in i for i in issues) and any("overlapping" in i for i in issues)


def test_every_request_has_a_designed_tool():
    assert {r["tool"] for r in load_requests()} == set(DESIGNED)
    assert len(load_requests()) == 40


def test_score_counts_same_job_tools_for_sprawl():
    pick_any_order_tool = lambda q: ("track_package", 1.0)
    s = score(SPRAWL, pick_any_order_tool, SAME_JOB)
    assert s["accuracy"] == 10 / 40          # right only on order-status requests


def test_live_picker_reads_tool_calls():
    from spoke_tools.cli import live_picker
    fake = llm.FakeLLM(lambda m: Reply("", tool_calls=[ToolCall("search_help", {"query": "x"})]))
    with llm.use(fake):
        s = score(DESIGNED, live_picker(DESIGNED))
    assert s["accuracy"] == 12 / 40


def test_footprint_is_small():
    assert footprint(DESIGNED) < 300
