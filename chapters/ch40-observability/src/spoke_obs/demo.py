"""A day of Spoke traffic through the Part IV agent, traced."""

from __future__ import annotations
import copy
import random
import re
from opentelemetry import trace
from playbook import llm
from spoke_agents.loop import run_agent
from spoke_agents.shop import Session, _db, make_tools
from spoke_agents.standin import agent_standin
from spoke_errors.traffic import traffic
from .tracing import SimClock, TracedLLM, setup, traced_tools, user_hash


def owner(order_id: int) -> int:
    row = _db().execute("SELECT customer_id FROM orders WHERE id = ?", (order_id,)).fetchone()
    return row[0] if row else 1


def sized(standin):
    """The rule-based stand-in, with token counts the size a real prompt would be:
    a system prompt and tool schemas of about 1,200 tokens, then the history."""

    def respond(msgs):
        reply = standin(msgs)
        reply.input_tokens = 1200 + sum(len(str(m.get("content") or "")) for m in msgs) // 4
        reply.output_tokens = len(reply.text) // 4 + 25 * len(reply.tool_calls)
        return reply

    return respond


def flaky(t, rng, rate=0.08):
    """The payments provider times out now and then."""
    g = copy.copy(t)

    def call(**args):
        if rng.random() < rate:
            raise TimeoutError("payments provider returned 503")
        return t.fn(**args)

    g.fn = call
    return g


# --8<-- [start:conversation]
def conversation(tracer, clock, t, retriever=None, capture=False):
    m = re.search(r"order (\d+)", t.question)
    customer = owner(int(m.group(1))) if m else 1
    tools = make_tools(Session(customer), retriever)
    tools["request_refund"] = flaky(tools["request_refund"], clock.rng)
    root = tracer.start_span("invoke_agent Spoke", start_time=clock.ns, attributes={
        "gen_ai.operation.name": "invoke_agent", "gen_ai.agent.name": "Spoke",
        "gen_ai.conversation.id": t.id, "spoke.tenant": t.tenant,
        "spoke.channel": t.channel, "spoke.intent": t.intent,
        "enduser.pseudo.id": user_hash(t.user),  # never the raw id
    })
    with trace.use_span(root, end_on_exit=False):  # (1) children attach to this trace
        model = TracedLLM(llm.FakeLLM(sized(agent_standin)), tracer, clock, capture=capture)
        with llm.use(model):
            run = run_agent(t.question, traced_tools(tools, tracer, clock), max_steps=6)
    root.set_attribute("spoke.steps", len(run.steps))
    root.end(end_time=clock.advance(5))
    return run
# --8<-- [end:conversation]


def day(n: int = 400, capture: bool = False, exporter=None, retriever=None):
    from spoke_rag.cli import build
    retriever = retriever or build()
    tracer, memory = setup(exporter)
    clock = SimClock()
    for t in traffic(n):
        conversation(tracer, clock, t, retriever, capture=capture)
        clock.advance(random.Random(t.id).expovariate(1 / 4000))  # gap to the next chat
    return memory.get_finished_spans()
