"""Provider-neutral model client (built in Chapter 12).

`complete()` and `stream()` route a model alias ("fast", "smart", or a full
model id) through LiteLLM, so chapters switch providers with one setting.
Tests swap in `FakeLLM` with `use(...)`, so they run offline and for free.
"""
from __future__ import annotations
import os
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable, Iterator

ALIASES = {
    "fast": os.getenv("PLAYBOOK_FAST_MODEL") or "anthropic/claude-haiku-5-5",
    "smart": os.getenv("PLAYBOOK_SMART_MODEL") or "anthropic/claude-sonnet-5-5",
}


@dataclass
class Reply:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0          # USD, as reported by the gateway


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

    def stream(self, model, msgs, max_tokens, temperature) -> Iterator[str]:
        litellm = _litellm()
        for part in litellm.completion(model=ALIASES.get(model, model), messages=msgs,
                                       max_tokens=max_tokens, temperature=temperature, stream=True):
            delta = part.choices[0].delta.content
            if delta:
                yield delta


@dataclass
class FakeLLM:
    """Offline stand-in. `respond` maps the full message list to a reply text."""
    respond: Callable[[list[dict]], str]
    calls: list[list[dict]] = field(default_factory=list)

    def complete(self, model, msgs, max_tokens, temperature) -> Reply:
        self.calls.append(msgs)
        text = self.respond(msgs)
        n_in = sum(len(str(m["content"]).split()) for m in msgs)
        return Reply(text, n_in, len(text.split()), 0.0)

    def stream(self, model, msgs, max_tokens, temperature) -> Iterator[str]:
        text = self.complete(model, msgs, max_tokens, temperature).text
        for i, word in enumerate(text.split(" ")):
            yield word if i == 0 else " " + word


_backend = LiteLLMBackend()


@contextmanager
def use(backend):
    """Temporarily route every call through `backend` (tests, demos)."""
    global _backend
    old, _backend = _backend, backend
    try:
        yield backend
    finally:
        _backend = old


def complete(model: str, system: str, user: str | None = None, messages: list | None = None,
             max_tokens: int = 1024, temperature: float = 0.0) -> Reply:
    return _backend.complete(model, _messages(system, user, messages), max_tokens, temperature)


def stream(model: str, system: str, user: str | None = None, messages: list | None = None,
           max_tokens: int = 1024, temperature: float = 0.0) -> Iterator[str]:
    return _backend.stream(model, _messages(system, user, messages), max_tokens, temperature)
