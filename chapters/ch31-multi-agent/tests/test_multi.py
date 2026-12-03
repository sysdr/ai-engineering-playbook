import pytest
from fastapi.testclient import TestClient
from playbook import llm
from spoke_agents.loop import run_agent
from spoke_agents.shop import Session, make_tools
from spoke_multi import standin
from spoke_multi.a2a import BASE, app, send
from spoke_multi.team import WORKER_SYSTEM, Brief, run_team


class OneDoc:
    def retrieve(self, q, groups, k=3):
        from types import SimpleNamespace as NS
        return [NS(doc_id="warranty-overview", text="Frames carry a lifetime warranty " * 20)], None


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setattr(standin, "LATENCY", 0)


def tools():
    return make_tools(Session(86), retriever=OneDoc())


def test_team_isolates_context_and_tools():
    with llm.use(llm.FakeLLM(standin.team_standin)):
        solo = run_agent(standin.EMAIL, tools(), system=WORKER_SYSTEM)
        team = run_team(standin.EMAIL, tools())
    assert len(team.briefs) == 3 and team.briefs[0].tools == ["order_status"]
    assert all(len(w.steps) == 1 for w in team.workers)  # one job each
    assert team.peak_context < solo.peak_context  # isolation shrinks the biggest prompt
    assert team.tokens > solo.tokens  # ...and costs more in total
    assert "Order 193 is delivered" in team.answer and "ERROR" not in team.answer


def test_brief_names_goal_tools_output_and_limits():
    text = Brief("Where is order 193?", ["order_status"]).text()
    for part in ("Goal:", "Tools: order_status", "Return:", "Limits:"):
        assert part in text


def test_subagent_cannot_call_tools_outside_its_brief():
    with llm.use(llm.FakeLLM(standin.team_standin)):
        mine = {"search_help": tools()["search_help"]}
        r = run_agent(Brief("Where is order 193?", ["search_help"]).text(), mine, system=WORKER_SYSTEM)
    assert r.steps[0].tool == "order_status"  # the model may still try...
    assert r.steps[0].result.startswith("ERROR: no tool named")  # ...and is refused


def test_agent_card_is_discoverable():
    card = TestClient(app).get("/.well-known/agent-card.json").json()
    iface = card["supportedInterfaces"][0]
    assert iface["protocolBinding"] == "JSONRPC" and iface["protocolVersion"] == "1.0"
    assert card["skills"][0]["id"] == "open-claim" and "url" not in card


def test_a2a_task_asks_for_input_then_completes():
    http = TestClient(app, base_url=BASE)
    t = send(http, "Frame crack, order 193")["result"]["task"]
    assert t["status"]["state"] == "TASK_STATE_INPUT_REQUIRED"
    t = send(http, "Serial SC-77120", task_id=t["id"])["result"]["task"]
    assert t["status"]["state"] == "TASK_STATE_COMPLETED"
    assert t["artifacts"][0]["parts"][0]["data"]["claim"] == "WC-193"
    assert "error" in send(http, "one more thing", task_id=t["id"])
    got = http.post("/a2a", json={"jsonrpc": "2.0", "id": 2, "method": "GetTask", "params": {"id": t["id"]}},
                    headers={"A2A-Version": "1.0"}).json()
    assert got["result"]["status"]["state"] == "TASK_STATE_COMPLETED"


def test_a2a_rejects_missing_version_header():
    r = TestClient(app).post("/a2a", json={"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {}})
    assert r.json()["error"]["message"] == "VersionNotSupportedError"
