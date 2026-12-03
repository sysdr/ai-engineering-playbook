import json
import numpy as np
from playbook import llm
from spoke_rag.cli import build
from spoke_adv.agentic import agentic_retrieve
from spoke_adv.cli import multihop_eval, contextual_eval
from spoke_adv.contextual import ContextWriter
from spoke_adv.graph import entities
from spoke_adv.maxsim import maxsim
from spoke_adv.queries import multi_query


def test_graph_beats_baseline_on_multidoc_slice():
    m = multihop_eval()
    assert m["graph"] >= m["baseline"] + 0.1


def test_entities():
    assert entities("Fits Amp Trail and SC-BT-750, Class 1, 35 Nm") == {"Amp Trail", "SC-BT-750", "Class 1", "35 Nm"}


def test_multi_query_survives_bad_json():
    r = build()
    with llm.use(llm.FakeLLM(lambda m: "not json")):
        chunks, qs = multi_query("return a bike and get a refund", r, ["public"])
    assert qs == ["return a bike and get a refund"] and chunks


def test_multi_query_fuses_subqueries():
    r = build()
    sub = json.dumps(["bike return window", "e-bike battery shipping by air"])
    with llm.use(llm.FakeLLM(lambda m: sub)):
        chunks, qs = multi_query("returning my ebike and flying with the battery", r, ["public"], k=8)
    docs = {c.doc_id for c in chunks}
    assert "returns-policy" in docs and "ebike-battery-shipping" in docs


def test_agentic_stops_within_budget():
    r = build()
    fake = llm.FakeLLM(lambda m: '{"enough": false, "next_query": "rental prices"}')
    with llm.use(fake):
        _, steps = agentic_retrieve("plan a trip", r, ["public"], max_steps=3)
    assert len(steps) == 3


def test_context_writer_caches(tmp_path):
    fake = llm.FakeLLM(lambda m: "This chunk is the returns table.")
    with llm.use(fake):
        w = ContextWriter(tmp_path / "ctx.json")
        a = w.context("doc", "chunk"); b = ContextWriter(tmp_path / "ctx.json").context("doc", "chunk")
    assert a == b and len(fake.calls) == 1


def test_maxsim_rewards_token_level_matches():
    q = np.array([[1.0, 0], [0, 1.0]])
    both = np.array([[1.0, 0], [0, 1.0]]); one = np.array([[1.0, 0], [1.0, 0]])
    assert maxsim(q, both) > maxsim(q, one)


def test_contextual_eval_runs():
    c = contextual_eval()
    assert 0 < c["plain"] <= 1 and 0 < c["contextual"] <= 1
