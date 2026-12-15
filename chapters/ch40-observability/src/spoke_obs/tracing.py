"""Trace every Spoke conversation with OpenTelemetry, using the GenAI semantic
conventions, without touching the agent loop itself.

Offline, models and tools answer instantly, so a simulated clock gives each
span a realistic duration. With a real model, drop the clock and spans take
their true time.
"""

from __future__ import annotations
import copy
import hashlib
import json
import random
import re
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind, Status, StatusCode
from playbook.tools import Tool


class SimClock:
    def __init__(self, seed: int = 40):
        self.ns, self.rng = 1_764_000_000 * 10**9, random.Random(seed)

    def advance(self, ms: float) -> int:
        self.ns += int(ms * 1e6)
        return self.ns


def tool_ms(name: str, rng: random.Random) -> float:
    if name == "order_status":  # the carrier API has a slow tail
        return rng.gauss(120, 25) if rng.random() > 0.09 else rng.gauss(2600, 400)
    return {"search_help": 90, "request_refund": 320, "handoff_to_human": 60}.get(name, 50) * rng.uniform(0.8, 1.3)


def setup(exporter=None) -> tuple[trace.Tracer, InMemorySpanExporter]:
    memory = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(memory))
    if exporter is not None:  # e.g. OTLP to Langfuse, Phoenix or any collector
        provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider.get_tracer("spoke"), memory


EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def redact(text: str) -> str:
    return EMAIL.sub("[email]", text)


# --8<-- [start:llm]
class TracedLLM:
    """Wraps any backend; every model call becomes one `chat` span."""

    def __init__(self, inner, tracer, clock: SimClock, provider="anthropic", capture=False):
        self.inner, self.tracer, self.clock = inner, tracer, clock
        self.provider, self.capture = provider, capture  # (1) content is opt-in

    def chat(self, model, msgs, tools, max_tokens, temperature):
        span = self.tracer.start_span(
            f"chat {model}", kind=SpanKind.CLIENT, start_time=self.clock.ns)
        reply = self.inner.chat(model, msgs, tools, max_tokens, temperature)
        ms = 380 + 0.4 * reply.input_tokens + 18 * reply.output_tokens
        span.set_attributes({
            "gen_ai.operation.name": "chat",
            "gen_ai.provider.name": self.provider,
            "gen_ai.request.model": model,
            "gen_ai.usage.input_tokens": reply.input_tokens,  # (2) cost lives here
            "gen_ai.usage.output_tokens": reply.output_tokens,
            "gen_ai.response.finish_reasons": ["tool_call" if reply.tool_calls else "stop"],
        })
        if self.capture:
            span.set_attribute("gen_ai.input.messages", redact(json.dumps(msgs[1:])))
            span.set_attribute("gen_ai.output.messages", redact(reply.text))
        span.end(end_time=self.clock.advance(ms * self.clock.rng.uniform(0.8, 1.4)))
        return reply
# --8<-- [end:llm]


# --8<-- [start:tools]
def traced_tools(tools: dict[str, Tool], tracer, clock: SimClock) -> dict[str, Tool]:
    def wrap(t: Tool) -> Tool:
        def call(**args):
            span = tracer.start_span(f"execute_tool {t.name}", start_time=clock.ns)
            span.set_attributes({"gen_ai.operation.name": "execute_tool",
                                 "gen_ai.tool.name": t.name})
            try:
                out = t.fn(**args)
                if isinstance(out, dict) and "error" in out:  # (1) a refusal is not an outage
                    span.set_attribute("spoke.tool.refused", str(out["error"])[:80])
            except Exception as e:  # (2) failures are marked, then re-raised
                span.set_status(Status(StatusCode.ERROR, str(e)))
                span.set_attribute("error.type", type(e).__name__)
                raise
            finally:
                span.end(end_time=clock.advance(tool_ms(t.name, clock.rng)))
            return out

        g = copy.copy(t)
        g.fn = call
        return g

    return {n: wrap(t) for n, t in tools.items()}
# --8<-- [end:tools]


def user_hash(user: str) -> str:
    """Link a user's traces without storing who they are."""
    return hashlib.sha256(f"spoke-salt:{user}".encode()).hexdigest()[:12]
