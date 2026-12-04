import pytest
from opentelemetry.trace import StatusCode
from spoke_obs.analysis import by_trace, head_sample, latency_table, ms, pct, tail_sample, tree
from spoke_obs.demo import day
from spoke_obs.tracing import redact, user_hash


@pytest.fixture(scope="module")
def spans():
    return day(120)


def test_every_span_belongs_to_one_conversation(spans):
    traces = by_trace(spans)
    assert len(traces) == 120
    for ss in traces.values():
        assert sum(s.parent is None for s in ss) == 1
        assert all(s.attributes["gen_ai.operation.name"] for s in ss)


def test_chat_spans_carry_genai_attributes_and_no_content_by_default(spans):
    chat = [s for s in spans if s.name.startswith("chat")]
    a = chat[0].attributes
    assert a["gen_ai.provider.name"] == "anthropic" and a["gen_ai.usage.input_tokens"] > 1000
    assert all("gen_ai.input.messages" not in s.attributes for s in chat)


def test_slow_tail_is_the_carrier_api(spans):
    rows = {name: p95 for name, _, _, p95, _ in latency_table(spans)}
    assert rows["execute_tool order_status"] > 2000 > pct([ms(s) for s in spans if s.name == "execute_tool search_help"], .95)


def test_tail_sampling_keeps_every_error(spans):
    traces = by_trace(spans)
    errs = {t for t, ss in traces.items() if any(s.status.status_code == StatusCode.ERROR for s in ss)}
    kept = tail_sample(traces, slow_ms=pct([ms(s) for s in spans if s.parent is None], .95))
    assert errs <= kept and len(kept) < len(traces) / 2
    assert len(head_sample(traces)) < len(traces) / 5


def test_tree_and_privacy(spans):
    tid, ss = next(iter(by_trace(spans).items()))
    assert tree(ss).splitlines()[0].strip().startswith("0 ms invoke_agent")
    assert redact("mail me at ana.b+1@example.com") == "mail me at [email]"
    assert user_hash("u001") == user_hash("u001") != "u001"
