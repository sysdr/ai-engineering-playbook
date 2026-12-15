"""Provider-neutral model client (built in Chapter 12).

`complete()` and `stream()` route a model alias ("fast", "smart", or a full
model id) through LiteLLM, so chapters switch providers with one setting.
Tests swap in `FakeLLM` with `use(...)`, so they run offline and for free.
"""
from __future__ import annotations
import json
import os
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable, Iterator

ALIASES = {
    "fast": os.getenv("PLAYBOOK_FAST_MODEL") or "anthropic/claude-haiku-5-5",
    "smart": os.getenv("PLAYBOOK_SMART_MODEL") or "anthropic/claude-sonnet-5-5",
}


@dataclass
class ToolCall:
    name: str
    args: dict
    id: str = field(default_factory=lambda: "call_" + uuid.uuid4().hex[:8])


@dataclass
class Reply:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0          # USD, as reported by the gateway
    tool_calls: list[ToolCall] = field(default_factory=list)

    def as_message(self) -> dict:
        """The assistant turn to append to the history (OpenAI format, as LiteLLM uses)."""
        m = {"role": "assistant", "content": self.text}
        if self.tool_calls:
            m["tool_calls"] = [{"id": c.id, "type": "function",
                                "function": {"name": c.name, "arguments": json.dumps(c.args)}}
                               for c in self.tool_calls]
        return m


def _messages(system: str, user: str | None, messages: list | None) -> list[dict]:
    msgs = [{"role": "system", "content": system}]
    if messages:
        msgs += messages
    if user is not None:
        msgs.append({"role": "user", "content": user})
    return msgs


def _litellm():
    try:
        import litellm  # lazy: offline tests need no provider SDKs
    except ImportError:
        raise SystemExit("This step calls a real model. Run `uv sync --all-packages "
                         "--extra llm` and set ANTHROPIC_API_KEY (or another "
                         "provider's key) first.") from None
    return litellm


class LiteLLMBackend:
    def complete(self, model, msgs, max_tokens, temperature) -> Reply:
        litellm = _litellm()
        resp = litellm.completion(model=ALIASES.get(model, model), messages=msgs,
                                  max_tokens=max_tokens, temperature=temperature)
        u = resp.usage
        return Reply(resp.choices[0].message.content or "", u.prompt_tokens,
                     u.completion_tokens, litellm.completion_cost(resp) or 0.0)

    def chat(self, model, msgs, tools, max_tokens, temperature) -> Reply:
        litellm = _litellm()
        resp = litellm.completion(model=ALIASES.get(model, model), messages=msgs, tools=tools,
                                  max_tokens=max_tokens, temperature=temperature)
        msg, u = resp.choices[0].message, resp.usage
        calls = [ToolCall(c.function.name, json.loads(c.function.arguments or "{}"), c.id)
                 for c in (msg.tool_calls or [])]
        return Reply(msg.content or "", u.prompt_tokens, u.completion_tokens,
                     litellm.completion_cost(resp) or 0.0, calls)

    def stream(self, model, msgs, max_tokens, temperature) -> Iterator[str]:
        litellm = _litellm()
        for part in litellm.completion(model=ALIASES.get(model, model), messages=msgs,
                                       max_tokens=max_tokens, temperature=temperature, stream=True):
            delta = part.choices[0].delta.content
            if delta:
                yield delta


@dataclass
class FakeLLM:
    """Offline stand-in. `respond` maps the full message list to a reply text,
    or to a Reply (for example one carrying tool calls)."""
    respond: Callable[[list[dict]], "str | Reply"]
    calls: list[list[dict]] = field(default_factory=list)

    def complete(self, model, msgs, max_tokens, temperature) -> Reply:
        self.calls.append(list(msgs))
        out = self.respond(msgs)
        n_in = sum(len(str(m.get("content") or "").split()) for m in msgs)
        if isinstance(out, Reply):
            out.input_tokens = out.input_tokens or n_in
            return out
        return Reply(out, n_in, len(out.split()), 0.0)

    def chat(self, model, msgs, tools, max_tokens, temperature) -> Reply:
        return self.complete(model, msgs, max_tokens, temperature)

    def stream(self, model, msgs, max_tokens, temperature) -> Iterator[str]:
        text = self.complete(model, msgs, max_tokens, temperature).text
        for i, word in enumerate(text.split(" ")):
            yield word if i == 0 else " " + word


_backend = LiteLLMBackend()


# --8<-- [start:core]
@contextmanager
def use(backend):
    """Temporarily route every call through `backend` (tests, demos)."""
    global _backend
    old, _backend = _backend, backend
    try:
        yield backend
    finally:
        _backend = old


def complete(model: str, system: str, user: str | None = None,
             messages: list | None = None,
             max_tokens: int = 1024, temperature: float = 0.0) -> Reply:
    msgs = _messages(system, user, messages)
    return _backend.complete(model, msgs, max_tokens, temperature)


def stream(model: str, system: str, user: str | None = None,
           messages: list | None = None,
           max_tokens: int = 1024, temperature: float = 0.0) -> Iterator[str]:
    msgs = _messages(system, user, messages)
    return _backend.stream(model, msgs, max_tokens, temperature)
# --8<-- [end:core]


def chat(model: str, system: str, messages: list, tools: list | None = None,
         max_tokens: int = 1024, temperature: float = 0.0) -> Reply:
    """One model turn that may ask for tools (Chapter 27). `tools` are JSON schemas."""
    return _backend.chat(model, _messages(system, None, messages), tools or None,
                         max_tokens, temperature)
