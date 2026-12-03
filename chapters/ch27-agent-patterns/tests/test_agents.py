import json
from playbook import llm
from playbook.llm import Reply, ToolCall
from playbook.tools import run_tool, tool
from spoke_agents import patterns
from spoke_agents.loop import run_agent
from spoke_agents.shop import Session, make_tools
from spoke_agents.standin import agent_standin, patterns_standin


class NoRetriever:
    def retrieve(self, q, groups, k=3):
        return [], None


def tools(customer=86):
    return make_tools(Session(customer), retriever=NoRetriever())


def test_tool_schema_from_signature():
    @tool
    def store_hours(city: str, day: str = "today") -> str:
        """Opening hours for one store."""
        return "10-6"
    s = store_hours.schema()["function"]
    assert s["name"] == "store_hours" and s["parameters"]["required"] == ["city"]
    assert s["parameters"]["properties"]["city"]["type"] == "string"


def test_tool_errors_come_back_as_text():
    t = tools()
    assert run_tool(t, "nope", {}).startswith("ERROR: no tool")
    assert "bad arguments" in run_tool(t, "order_status", {"id": 1})


def test_other_customers_orders_are_invisible():
    out = json.loads(run_tool(tools(customer=86), "order_status", {"order_id": 90}))
    assert "error" in out and "status" not in out


def test_refund_rules_live_in_code():
    t = tools(86)
    assert json.loads(run_tool(t, "request_refund", {"order_id": 193, "reason": "fit"}))["refund"] == "requested"
    old = json.loads(run_tool(tools(117), "request_refund", {"order_id": 9, "reason": "x"}))
    assert "window" in old["error"]


def test_loop_answers_after_tools():
    with llm.use(llm.FakeLLM(agent_standin)):
        run = run_agent("Where is order 193?", tools())
    assert run.stopped == "answered" and [s.tool for s in run.steps] == ["order_status"]


def test_loop_stops_at_step_budget():
    always = llm.FakeLLM(lambda m: Reply("", tool_calls=[ToolCall("order_status", {"order_id": 193})]))
    with llm.use(always):
        run = run_agent("loop forever", tools(), max_steps=4)
    assert run.stopped == "step_budget" and len(run.steps) == 4 and run.answer is None


def test_tool_results_are_linked_to_calls():
    fake = llm.FakeLLM(agent_standin)
    with llm.use(fake):
        run_agent("Where is order 193?", tools())
    last = fake.calls[-1]
    call_id = last[-2]["tool_calls"][0]["id"]
    assert last[-1] == {"role": "tool", "tool_call_id": call_id, "content": last[-1]["content"]}


def test_five_patterns_offline():
    with llm.use(llm.FakeLLM(patterns_standin)):
        assert patterns.chain("hi")["status"] == "needs_info"
        assert patterns.route("do you sell kayaks") == "other"
        assert patterns.parallel_check("We guarantee it.", "refund?")["pass"] is False
        assert len(patterns.orchestrate("compare bikes")["plan"]) == 3
        assert patterns.evaluate_optimize("x" * 300, "short")["rounds"] == 2
